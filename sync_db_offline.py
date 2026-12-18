import sqlite3, json
from pathlib import Path
from datetime import datetime

DB_PATH = Path("Historique/bvmt_live.db")
OUT_JS = Path("Historique/bvmt_offline_db.js")

def build_offline_db():
    con = sqlite3.connect(str(DB_PATH))
    con.execute("PRAGMA wal_checkpoint(TRUNCATE);")
    cur = con.cursor()

    # Stats Achat/Vente par (valeur, seance_iso) depuis ticks_live + synthese_cloture
    av_map = {}
    for val_k, iso_k, st_k, sq_k in cur.execute(
        "SELECT UPPER(valeur), seance_iso, UPPER(COALESCE(statut,'NEUTRE')), COALESCE(SUM(delta_qte),0) FROM ticks_live GROUP BY UPPER(valeur), seance_iso, UPPER(COALESCE(statut,'NEUTRE'))"
    ):
        d = av_map.setdefault((val_k, iso_k), {"ACHAT": 0.0, "VENTE": 0.0, "NEUTRE": 0.0})
        if st_k in d:
            d[st_k] += float(sq_k or 0)
        else:
            d["NEUTRE"] += float(sq_k or 0)

    cols_sc = {c[1] for c in cur.execute("PRAGMA table_info(synthese_cloture)").fetchall()}
    cv_map = {}
    if {"qte_ach", "qte_ven"}.issubset(cols_sc):
        for val_k, iso_k, qa_s, qv_s, qn_s, cv_s, cl_s in cur.execute(
            "SELECT UPPER(valeur), seance_iso, COALESCE(qte_ach,0), COALESCE(qte_ven,0), COALESCE(qte_neu,0), cloture_veille, cloture FROM synthese_cloture ORDER BY seance_iso ASC"
        ):
            if cv_s or cl_s:
                cv_map[val_k] = float(cv_s or cl_s or 0.0)
            if (val_k, iso_k) not in av_map and (float(qa_s or 0) + float(qv_s or 0) + float(qn_s or 0)) > 0:
                av_map[(val_k, iso_k)] = {"ACHAT": float(qa_s or 0), "VENTE": float(qv_s or 0), "NEUTRE": float(qn_s or 0)}

    # Bougies natives structurees JSON par valeur et UT (0 CSV)
    bougies_map = {}
    cal_set = set()
    cmu_compact = []
    for val, s_fr, s_iso, ut, bh, ouv, ph, pb, clot, vol, cap, nbt, ver in cur.execute(
        "SELECT valeur, seance, seance_iso, ut, bucket_heure, ouverture, plus_haut, plus_bas, cloture, volume, capitaux, nb_ticks, statut_verrou FROM chandeliers_multi_ut WHERE cloture > 0 AND ut IN ('1J', '5m') ORDER BY seance_iso ASC, bucket_heure ASC"
    ):
        val_u = str(val).strip().upper()
        if s_iso:
            cal_set.add(s_iso)
        vol_b = float(vol or 0.0)
        d_av = av_map.get((val_u, s_iso))
        if d_av and (d_av["ACHAT"] + d_av["VENTE"] + d_av["NEUTRE"]) > 0:
            tot_s = d_av["ACHAT"] + d_av["VENTE"] + d_av["NEUTRE"]
            qa_b = round(vol_b * (d_av["ACHAT"] / tot_s), 2)
            qv_b = round(vol_b * (d_av["VENTE"] / tot_s), 2)
            qn_b = max(0.0, round(vol_b - qa_b - qv_b, 2))
        else:
            o_b, c_b = float(ouv or 0.0), float(clot or 0.0)
            if c_b > o_b:
                qa_b, qv_b, qn_b = round(vol_b * 0.72, 2), round(vol_b * 0.28, 2), 0.0
            elif c_b < o_b:
                qa_b, qv_b, qn_b = round(vol_b * 0.28, 2), round(vol_b * 0.72, 2), 0.0
            else:
                qa_b, qv_b, qn_b = round(vol_b * 0.50, 2), round(vol_b * 0.50, 2), 0.0

        b_obj = {
            "seance": s_fr, "date_iso": s_iso, "heure": bh,
            "open": ouv, "high": ph, "low": pb, "close": clot,
            "volume": vol_b, "capitaux": cap, "nb_ticks": nbt or 1, "verrou": ver,
            "qte_ach": qa_b, "qte_ven": qv_b, "qte_neu": qn_b
        }
        bougies_map.setdefault(val_u, {}).setdefault(ut, []).append(b_obj)
        cmu_compact.append([val, s_fr, s_iso, ut, bh, ouv, ph, pb, clot, vol_b, cap, nbt or 1])

    cal_iso = sorted(cal_set)
    seances_desc = sorted({(f"{d[8:10]}{d[5:7]}{d[0:4]}", d) for d in cal_iso if len(d) == 10}, key=lambda x: x[1], reverse=True)

    marche_580_list = [
        {"ISIN": str(r[0] or ""), "Valeur": str(r[1] or r[0] or "").strip(), "Compartiment": str(r[2] or "").strip()}
        for r in cur.execute("SELECT isin, valeur, compartiment FROM marche_580 ORDER BY valeur ASC")
        if (r[1] or r[0])
    ]

    ticks_map = {}
    for val_t, iso_t, hr_t, px_t, dq_t, st_t, nat_t, qs_t, cap_t, cv_t, ouv_t, rl_t in cur.execute(
        "SELECT UPPER(valeur), seance_iso, heure, cours, COALESCE(NULLIF(delta_qte,0),1), COALESCE(statut,'ACHAT'), COALESCE(nature_operation,''), COALESCE(qte_seance,0), COALESCE(capitaux,0), COALESCE(cloture_veille,0), COALESCE(ouverture,0), COALESCE(raw_line,'') FROM ticks_live WHERE cours > 0 AND seance_iso IN (SELECT DISTINCT seance_iso FROM ticks_live ORDER BY seance_iso DESC LIMIT 7) ORDER BY seance_iso ASC, idx ASC"
    ):
        ticks_map.setdefault(val_t, {}).setdefault(iso_t, []).append([hr_t, px_t, dq_t, st_t, nat_t, qs_t, cap_t, cv_t, ouv_t, rl_t])

    vagues_map = {}
    for val_v, iso_v, v_idx, sens_v, hd_v, hf_v, pd_v, pf_v, ph_v, pb_v, cq_v, cv_v, cmp_v, nt_v, nat_v, som_v in cur.execute(
        "SELECT UPPER(valeur), seance_iso, vague_idx, sens, heure_deb, heure_fin, prix_deb, prix_fin, prix_haut, prix_bas, cumul_qte, cumul_vol, cmp_vague, nb_ticks, nature_dominante, sommets_json FROM vagues_polygonales ORDER BY vague_idx ASC"
    ):
        vagues_map.setdefault(val_v, {}).setdefault(iso_v, []).append({
            "vague_idx": v_idx, "sens": sens_v, "heure_deb": hd_v, "heure_fin": hf_v,
            "prix_deb": pd_v, "prix_fin": pf_v, "prix_haut": ph_v, "prix_bas": pb_v,
            "cumul": cq_v, "cumul_vol": cv_v, "cmp": cmp_v, "nb_ticks": nt_v,
            "nature": nat_v, "ticks": json.loads(som_v or "[]")
        })

    cam_map = {}
    for val_c, iso_c, hd_c, hf_c, qa_c, va_c, ca_c, ta_c, qv_c, vv_c, cv_c, tv_c, qn_c, vn_c, cn_c, tn_c, vt_c, ct_c, tt_c, ag_c, nv_c in cur.execute(
        "SELECT UPPER(valeur), seance_iso, h_deb, h_fin, qte_ach, vol_ach, cmp_ach, ticks_ach, qte_ven, vol_ven, cmp_ven, ticks_ven, qte_neu, vol_neu, cmp_neu, ticks_neu, vol_total, cap_total, ticks_total, agressivite_ach_pct, nb_vagues FROM stats_camembert_seance"
    ):
        cam_map.setdefault(val_c, {})[iso_c] = {
            "h_deb": hd_c, "h_fin": hf_c, "qte_ach": qa_c, "vol_ach": va_c, "cmp_ach": ca_c, "ticks_ach": ta_c,
            "qte_ven": qv_c, "vol_ven": vv_c, "cmp_ven": cv_c, "ticks_ven": tv_c,
            "qte_neu": qn_c, "vol_neu": vn_c, "cmp_neu": cn_c, "ticks_neu": tn_c,
            "volume": vt_c, "capitaux": ct_c, "nb_ticks": tt_c, "agressivite_ach_pct": ag_c, "nb_vagues": nv_c
        }

    bundle = {
        "generated_at": datetime.now().isoformat(),
        "marche_580": marche_580_list,
        "ticks_live": ticks_map,
        "source": "SQLITE_JSON_NATIF_PUR",
        "zero_csv": True,
        "cal_iso": cal_iso,
        "seances_desc": [{"seance": s, "date_iso": d, "date_fr": f"{d[8:10]}/{d[5:7]}/{d[0:4]}"} for s, d in seances_desc],
        "cloture_veille": cv_map,
        "bougies": bougies_map,
        "vagues_precalc": vagues_map,
        "camembert_precalc": cam_map
    }
    OUT_JS.write_text("window.__BVMT_OFFLINE_DB = " + json.dumps(bundle, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")
    print(f"Etape 1/4 OK : {OUT_JS} genere en JSON pur ({OUT_JS.stat().st_size} octets, {len(cmu_compact)} bougies, {len(cal_iso)} seances, 0 CSV)")
    con.close()

if __name__ == "__main__":
    build_offline_db()