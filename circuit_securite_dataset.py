"""
Circuit de Securite Cryptographique & Auto-Reparation du Dataset Hugging Face (HafDev/ch-wavecandle-data).
"""
import gzip
import hashlib
import json
import shutil
import sqlite3
import tempfile
import zipfile
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

from huggingface_hub import CommitOperationAdd, CommitOperationDelete, HfApi, hf_hub_download

import config_adresses as ca
from config_adresses import ch_gerer_erreur

TZ_TN = timezone(timedelta(hours=1))
TABLES_CRITIQUES = ("marche_580", "ticks_live", "vagues_polygonales", "synthese_cloture", "chandeliers_multi_ut")


def sha256_fichier(filepath: Path) -> str:
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while True:
            chunk = f.read(1048576)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def inspecter_base_locale(db_path: Path) -> dict:
    db_path = Path(db_path)
    if not db_path.is_file():
        return {"ok": False, "erreur": f"Base introuvable : {db_path}"}
    sz_octets = db_path.stat().st_size
    if sz_octets < 5 * 1024 * 1024:
        return {"ok": False, "erreur": f"Taille base anormale ({sz_octets} octets)"}
    con = sqlite3.connect(f"file:{str(db_path).replace(chr(92), '/')}?mode=ro", uri=True, timeout=15.0)
    try:
        ic = con.execute("PRAGMA integrity_check").fetchone()[0]
        if str(ic).lower() != "ok":
            return {"ok": False, "erreur": f"PRAGMA integrity_check={ic}"}
        tables = {r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()}
        manquantes = sorted(set(TABLES_CRITIQUES) - tables)
        if manquantes:
            return {"ok": False, "erreur": f"Tables manquantes : {manquantes}"}
        compteurs = {}
        for t in TABLES_CRITIQUES:
            compteurs[t] = int(con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0])
        if compteurs["marche_580"] < 580:
            return {"ok": False, "erreur": f"Referentiel marche_580 incomplet ({compteurs['marche_580']} < 580)"}
        derniere_seance = con.execute("SELECT MAX(seance_iso) FROM ticks_live").fetchone()[0] or ""
        nb_seances = int(con.execute("SELECT COUNT(DISTINCT seance_iso) FROM ticks_live").fetchone()[0])
    finally:
        con.close()
    digest = sha256_fichier(db_path)
    return {
        "ok": True,
        "sha256": digest,
        "taille_octets": sz_octets,
        "taille_mo": round(sz_octets / (1024 * 1024), 2),
        "derniere_seance": str(derniere_seance),
        "nb_seances_ticks": nb_seances,
        "compteurs": compteurs,
    }


def auditer_integrite_base_et_dataset(db_path: Path, verifier_cloud: bool = True) -> dict:
    local_rep = inspecter_base_locale(db_path)
    res = {"ok": bool(local_rep.get("ok")), "local": local_rep, "cloud": {}}
    if not verifier_cloud:
        return res
    try:
        _, hf_tok = ca.charger_tokens()
        ds_repo = ca.ADRESSES.get("HF_DATASET_DATA", "HafDev/ch-wavecandle-data")
        api = HfApi(token=hf_tok)
        info = api.dataset_info(ds_repo)
        files = sorted([s.rfilename for s in (info.siblings or [])])
        jalons = [f for f in files if f.startswith("jalons/jalon_") and f.endswith(".zip")]
        bn_files = [f for f in files if f.startswith("boite_noire_10s/seance_") and f.endswith(".jsonl.gz")]
        manifeste = {}
        if "jalons/MANIFESTE_INTEGRITE.json" in files:
            m_fp = hf_hub_download(repo_id=ds_repo, filename="jalons/MANIFESTE_INTEGRITE.json", repo_type="dataset", token=hf_tok, force_download=True)
            manifeste = json.loads(Path(m_fp).read_text(encoding="utf-8"))
        sha_manifeste = str(manifeste.get("bvmt_live_db", {}).get("sha256") or "")
        concordance_sha = bool(sha_manifeste and local_rep.get("sha256") == sha_manifeste)
        res["cloud"] = {
            "dataset_repo": ds_repo,
            "nb_jalons": len(jalons),
            "dernier_jalon": jalons[-1] if jalons else None,
            "nb_boite_noire_10s": len(bn_files),
            "manifeste_present": bool(manifeste),
            "sha256_manifeste": sha_manifeste,
            "concordance_sha256": concordance_sha,
            "derniere_seance_manifeste": manifeste.get("bvmt_live_db", {}).get("derniere_seance", ""),
        }
        if sha_manifeste and not concordance_sha:
            res["ok"] = False
            res["alerte"] = f"Divergence SHA-256 locale ({local_rep.get('sha256', '')[:12]}...) vs manifeste ({sha_manifeste[:12]}...)"
    except Exception as _e_aud:
        ch_gerer_erreur("circuit_securite_dataset.py:auditer_integrite", _e_aud)
        res["cloud"]["erreur"] = str(_e_aud)
    return res


def sceller_jalon_dataset_hf(db_path: Path, label: str = "cloture", inclure_db_maitre: bool = True, garder_jalons: int = 5) -> dict:
    db_path = Path(db_path)
    rep = inspecter_base_locale(db_path)
    if not rep.get("ok"):
        raise RuntimeError(f"[CIRCUIT-SECURITE] Refus scellement jalon : {rep.get('erreur')}")

    _, hf_tok = ca.charger_tokens()
    if not hf_tok:
        raise RuntimeError("[CIRCUIT-SECURITE] Token HF absent.")
    ds_repo = ca.ADRESSES.get("HF_DATASET_DATA", "HafDev/ch-wavecandle-data")
    api = HfApi(token=hf_tok)

    ts_tag = datetime.now(TZ_TN).strftime("%Y%m%d_%H%M%S")
    clean_lbl = "".join(c if c.isalnum() or c in ("_", "-") else "_" for c in str(label or "jalon"))[:32]
    jalon_rel = f"jalons/jalon_{ts_tag}_{clean_lbl}.zip"

    info = api.dataset_info(ds_repo)
    hf_commit_sha = str(getattr(info, "sha", "") or "")
    existing_files = sorted([s.rfilename for s in (info.siblings or [])])
    existing_jalons = [f for f in existing_files if f.startswith("jalons/jalon_") and f.endswith(".zip")]
    bn_files = [f for f in existing_files if f.startswith("boite_noire_10s/seance_") and f.endswith(".jsonl.gz")]

    manifeste = {
        "schema_version": "v4.0-PRO-SEC-COMPACT",
        "scelle_le_tunis": datetime.now(TZ_TN).strftime("%Y-%m-%d %H:%M:%S"),
        "jalon_actif": jalon_rel,
        "hf_dataset_commit_sha": hf_commit_sha,
        "bvmt_live_db": {
            "path": "Historique/bvmt_live.db",
            "sha256": rep["sha256"],
            "taille_octets": rep["taille_octets"],
            "taille_mo": rep["taille_mo"],
            "derniere_seance": rep["derniere_seance"],
            "nb_seances_ticks": rep["nb_seances_ticks"],
            "compteurs": rep["compteurs"],
        },
        "boite_noire_10s": {
            "nb_seances_archivees": len(bn_files),
            "fichiers": bn_files,
        },
    }

    root_dir = db_path.resolve().parent.parent
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_p = Path(tmpdir)
        manifest_fp = tmp_p / "MANIFESTE_INTEGRITE.json"
        manifest_fp.write_text(json.dumps(manifeste, indent=2, ensure_ascii=False), encoding="utf-8")

        rescue_db = tmp_p / "bvmt_rescue_10s.db"
        con_src = sqlite3.connect(f"file:{str(db_path).replace(chr(92), '/')}?mode=ro", uri=True, timeout=15.0)
        con_dst = sqlite3.connect(str(rescue_db))
        try:
            recent_iso = [r[0] for r in con_src.execute("SELECT DISTINCT seance_iso FROM ticks_live ORDER BY seance_iso DESC LIMIT 10").fetchall()]
            for tbl_ref in ("marche_580", "fondamentaux_predictifs_bvmt"):
                row_ddl = con_src.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name=?", (tbl_ref,)).fetchone()
                if row_ddl and row_ddl[0]:
                    con_dst.execute(row_ddl[0])
                    rows_r = con_src.execute(f"SELECT * FROM {tbl_ref}").fetchall()
                    if rows_r:
                        con_dst.executemany(f"INSERT INTO {tbl_ref} VALUES ({','.join(['?']*len(rows_r[0]))})", rows_r)
            if recent_iso:
                ph = ",".join(["?"] * len(recent_iso))
                for tbl_s in ("ticks_live", "vagues_polygonales", "stats_camembert_seance", "synthese_cloture", "chandeliers_multi_ut"):
                    row_ddl = con_src.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name=?", (tbl_s,)).fetchone()
                    if row_ddl and row_ddl[0]:
                        con_dst.execute(row_ddl[0])
                        rows_s = con_src.execute(f"SELECT * FROM {tbl_s} WHERE seance_iso IN ({ph})", recent_iso).fetchall()
                        if rows_s:
                            con_dst.executemany(f"INSERT INTO {tbl_s} VALUES ({','.join(['?']*len(rows_s[0]))})", rows_s)
            con_dst.commit()
        finally:
            con_dst.close()
            con_src.close()

        zip_fp = tmp_p / f"jalon_{ts_tag}_{clean_lbl}.zip"
        with zipfile.ZipFile(zip_fp, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
            zf.write(manifest_fp, arcname="MANIFESTE_INTEGRITE.json")
            zf.write(rescue_db, arcname="Historique/bvmt_rescue_10s.db")
            for rel_code in ("config_adresses.py", "circuit_securite_dataset.py", "engine/ch_wavecandle_engine.py", "lexique_bvmt.py", "quant_data_server.py", "frontal_services_server.py"):
                cfp = root_dir / rel_code
                if cfp.is_file():
                    zf.write(cfp, arcname=rel_code)

        ops: list = [
            CommitOperationAdd(path_in_repo=jalon_rel, path_or_fileobj=str(zip_fp)),
            CommitOperationAdd(path_in_repo="jalons/MANIFESTE_INTEGRITE.json", path_or_fileobj=str(manifest_fp)),
        ]
        if inclure_db_maitre:
            ops.append(CommitOperationAdd(path_in_repo="Historique/bvmt_live.db", path_or_fileobj=str(db_path)))

        all_jalons = sorted(existing_jalons + [jalon_rel])
        for old_j in all_jalons[:-max(1, int(garder_jalons))]:
            ops.append(CommitOperationDelete(path_in_repo=old_j))

        cm = api.create_commit(
            repo_id=ds_repo,
            repo_type="dataset",
            operations=ops,
            commit_message=f"sec(jalon): {jalon_rel} | SHA256={rep['sha256'][:12]} | seance={rep['derniere_seance']}"
        )
        return {
            "ok": True,
            "jalon": jalon_rel,
            "sha256": rep["sha256"],
            "derniere_seance": rep["derniere_seance"],
            "commit_url": cm.commit_url,
        }


def auto_reparer_depuis_boite_noire_et_jalons(db_path: Path) -> dict:
    db_path = Path(db_path)
    _, hf_tok = ca.charger_tokens()
    if not hf_tok:
        return {"ok": False, "erreur": "HF_TOKEN absent"}
    ds_repo = ca.ADRESSES.get("HF_DATASET_DATA", "HafDev/ch-wavecandle-data")
    api = HfApi(token=hf_tok)
    info = api.dataset_info(ds_repo)
    files = sorted([s.rfilename for s in (info.siblings or [])])

    rep = inspecter_base_locale(db_path)
    restaure_jalon = False
    if not rep.get("ok"):
        jalons = [f for f in files if f.startswith("jalons/jalon_") and f.endswith(".zip")]
        if jalons:
            z_dl = hf_hub_download(repo_id=ds_repo, filename=jalons[-1], repo_type="dataset", token=hf_tok, force_download=True)
            with tempfile.TemporaryDirectory() as td:
                with zipfile.ZipFile(z_dl, "r") as zf:
                    zf.extract("Historique/bvmt_live.db", path=td)
                db_path.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(Path(td) / "Historique" / "bvmt_live.db", db_path)
            restaure_jalon = True

    bn_files = [f for f in files if f.startswith("boite_noire_10s/seance_") and f.endswith(".jsonl.gz")]
    seances_rehydratees = []
    if bn_files and db_path.is_file():
        con = sqlite3.connect(str(db_path), timeout=30.0)
        try:
            presentes = {r[0] for r in con.execute("SELECT DISTINCT seance_iso FROM ticks_live").fetchall()}
            from engine.ch_wavecandle_engine import calculer_vagues_et_camembert_seance
            for bn_rel in bn_files[-10:]:
                iso_bn = bn_rel.replace("boite_noire_10s/seance_", "").replace(".jsonl.gz", "")
                if iso_bn in presentes:
                    continue
                gz_dl = hf_hub_download(repo_id=ds_repo, filename=bn_rel, repo_type="dataset", token=hf_tok, force_download=True)
                raw_lines = gzip.decompress(Path(gz_dl).read_bytes()).decode("utf-8", errors="replace").splitlines()
                idx_v, q_v, c_v = defaultdict(int), defaultdict(float), defaultdict(float)
                o_v, h_v, l_v, last_v = {}, {}, {}, {}
                rows_tk = []
                for rl in raw_lines:
                    if not rl.strip():
                        continue
                    tk = json.loads(rl)
                    vu = str(tk.get("ticker") or tk.get("valeur") or "").strip().upper()
                    hr = str(tk.get("heure") or "09:00:00").strip()
                    px = float(tk.get("prix") or tk.get("cours") or 0.0)
                    qt = float(tk.get("qte") or tk.get("delta_qte") or 0.0)
                    sn = str(tk.get("sens") or tk.get("statut") or "NEUTRE").strip().upper()
                    nat = str(tk.get("nature") or tk.get("nature_operation") or "CONTINUATION").strip()
                    if not vu or px <= 0 or qt <= 0:
                        continue
                    idx_v[vu] += 1
                    q_v[vu] += qt
                    c_v[vu] = round(c_v[vu] + px * qt, 3)
                    if vu not in o_v:
                        o_v[vu] = h_v[vu] = l_v[vu] = px
                    else:
                        h_v[vu] = max(h_v[vu], px)
                        l_v[vu] = min(l_v[vu], px)
                    last_v[vu] = px
                    s_code = iso_bn.replace("-", "")
                    s_fr = "/".join(reversed(iso_bn.split("-")))
                    rows_tk.append((s_code, iso_bn, vu, idx_v[vu], hr, px, 0.0, q_v[vu], qt, c_v[vu], o_v[vu], h_v[vu], l_v[vu], o_v[vu], sn, "", hr, nat, "Seance ordinaire (Negociation)", s_fr))
                if rows_tk:
                    con.executemany(
                        "INSERT OR IGNORE INTO ticks_live (seance, seance_iso, valeur, idx, heure, cours, variation, qte_seance, delta_qte, capitaux, ouverture, plus_haut, plus_bas, cloture_veille, statut, raw_line, heure_python, nature_operation, phase_reglementaire, date_seance_fr) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                        rows_tk
                    )
                    con.commit()
                    calculer_vagues_et_camembert_seance(db_path, iso_bn, iso_bn.replace("-", ""))
                    seances_rehydratees.append(iso_bn)
        finally:
            con.close()

    return {"ok": True, "restaure_jalon": restaure_jalon, "seances_rehydratees": seances_rehydratees}


if __name__ == "__main__":
    import sys as _sys
    _root = Path(__file__).resolve().parent
    _db = _root / "Historique" / "bvmt_live.db"
    _cmd = _sys.argv[1] if len(_sys.argv) > 1 else "audit"
    if _cmd == "jalon":
        _lbl = _sys.argv[2] if len(_sys.argv) > 2 else "manuel"
        print(json.dumps(sceller_jalon_dataset_hf(_db, label=_lbl, inclure_db_maitre=False), indent=2, ensure_ascii=False))
    elif _cmd == "repair":
        print(json.dumps(auto_reparer_depuis_boite_noire_et_jalons(_db), indent=2, ensure_ascii=False))
    else:
        print(json.dumps(auditer_integrite_base_et_dataset(_db, verifier_cloud=True), indent=2, ensure_ascii=False))
