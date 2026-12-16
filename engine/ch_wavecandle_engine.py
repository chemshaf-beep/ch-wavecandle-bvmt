import json
import sqlite3
from collections import defaultdict
from datetime import datetime, timezone, timedelta
from pathlib import Path

TZ_TN = timezone(timedelta(hours=1))

SCHEMA_ENGINE_SQL = """
CREATE TABLE IF NOT EXISTS vagues_polygonales (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    seance TEXT NOT NULL,
    seance_iso TEXT NOT NULL,
    valeur TEXT NOT NULL,
    vague_idx INTEGER NOT NULL,
    sens TEXT NOT NULL,
    heure_deb TEXT NOT NULL,
    heure_fin TEXT NOT NULL,
    prix_deb REAL NOT NULL,
    prix_fin REAL NOT NULL,
    prix_haut REAL NOT NULL,
    prix_bas REAL NOT NULL,
    cumul_qte REAL NOT NULL,
    cumul_vol REAL NOT NULL,
    cmp_vague REAL NOT NULL,
    nb_ticks INTEGER NOT NULL,
    nature_dominante TEXT,
    sommets_json TEXT NOT NULL,
    UNIQUE(seance_iso, valeur, vague_idx)
);
CREATE INDEX IF NOT EXISTS idx_vagues_poly_lookup ON vagues_polygonales(seance_iso, valeur, vague_idx);

CREATE TABLE IF NOT EXISTS stats_camembert_seance (
    seance TEXT NOT NULL,
    seance_iso TEXT NOT NULL,
    valeur TEXT NOT NULL,
    h_deb TEXT NOT NULL,
    h_fin TEXT NOT NULL,
    qte_ach REAL NOT NULL,
    vol_ach REAL NOT NULL,
    cmp_ach REAL NOT NULL,
    ticks_ach INTEGER NOT NULL,
    qte_ven REAL NOT NULL,
    vol_ven REAL NOT NULL,
    cmp_ven REAL NOT NULL,
    ticks_ven INTEGER NOT NULL,
    qte_neu REAL NOT NULL,
    vol_neu REAL NOT NULL,
    cmp_neu REAL NOT NULL,
    ticks_neu INTEGER NOT NULL,
    vol_total REAL NOT NULL,
    cap_total REAL NOT NULL,
    ticks_total INTEGER NOT NULL,
    agressivite_ach_pct REAL NOT NULL,
    nb_vagues INTEGER NOT NULL,
    updated_at TEXT NOT NULL,
    PRIMARY KEY (seance_iso, valeur)
);
"""

def init_tables_moteur(con: sqlite3.Connection):
    con.executescript(SCHEMA_ENGINE_SQL)
    con.commit()

def calculer_vagues_et_camembert_seance(db_path: Path, seance_iso: str, seance_code: str = ""):
    con = sqlite3.connect(str(db_path), timeout=30)
    init_tables_moteur(con)
    cur = con.cursor()

    if not seance_code:
        r_sc = cur.execute("SELECT seance FROM ticks_live WHERE seance_iso=? LIMIT 1", (seance_iso,)).fetchone()
        seance_code = str(r_sc[0]) if r_sc else seance_iso.replace("-", "")

    rows = cur.execute("""
        SELECT rowid, valeur, idx, heure, cours, delta_qte, capitaux, statut, alerte_volatilis, nature_operation
        FROM ticks_live
        WHERE seance_iso = ?
        ORDER BY valeur ASC, idx ASC, heure ASC, rowid ASC
    """, (seance_iso,)).fetchall()

    par_valeur = defaultdict(list)
    for r in rows:
        val = str(r[1] or "").strip().upper()
        if val:
            par_valeur[val].append(r)

    cur.execute("DELETE FROM vagues_polygonales WHERE seance_iso = ?", (seance_iso,))
    cur.execute("DELETE FROM stats_camembert_seance WHERE seance_iso = ?", (seance_iso,))

    batch_vagues = []
    batch_cam = []
    ticks_updates = []
    now_str = datetime.now(TZ_TN).strftime("%Y-%m-%d %H:%M:%S")

    for val, tks in sorted(par_valeur.items()):
        vagues_val = []
        cur_v = None
        last_sens = None

        q_a = v_a = t_a = 0
        q_v = v_v = t_v = 0
        q_n = v_n = t_n = 0

        for rid, _, idx, hr, px, dq, cap, statut, alerte_vol, nat_op in tks:
            px = float(px or 0.0)
            dq = float(dq or 0.0)
            if px <= 0 or dq <= 0:
                continue
            dv = round(px * dq, 3)
            sens = str(statut or "NEUTRE").strip().upper()
            if sens not in ("ACHAT", "VENTE", "NEUTRE"):
                sens = "NEUTRE"

            if sens == "ACHAT":
                q_a += dq; v_a = round(v_a + dv, 3); t_a += 1
            elif sens == "VENTE":
                q_v += dq; v_v = round(v_v + dv, 3); t_v += 1
            else:
                q_n += dq; v_n = round(v_n + dv, 3); t_n += 1

            # Règle stricte : un nouveau DEBUT s'ouvre UNIQUEMENT lors d'un changement de sens (ACHAT / VENTE / NEUTRE)
            # et clôture la vague précédente à sa dernière CONTINUATION (jamais sur un changement de prix).
            est_nouveau_debut = (cur_v is None or sens != last_sens)
            tag_tick = "DEBUT" if est_nouveau_debut else "CONTINUATION"
            ticks_updates.append((tag_tick, rid))

            if est_nouveau_debut:
                if cur_v is not None:
                    vagues_val.append(cur_v)
                cur_v = {
                    "vague_idx": len(vagues_val) + 1,
                    "sens": sens,
                    "heure_deb": str(hr),
                    "heure_fin": str(hr),
                    "prix_deb": px,
                    "prix_fin": px,
                    "prix_haut": px,
                    "prix_bas": px,
                    "cumul_qte": dq,
                    "cumul_vol": dv,
                    "nb_ticks": 1,
                    "natures": defaultdict(int),
                    "ticks": [{"h": str(hr), "px": px, "q": dq, "tag": "DEBUT"}]
                }
                cur_v["natures"][str(nat_op or "CONTINUATION")] += 1
            else:
                cur_v["heure_fin"] = str(hr)
                cur_v["prix_fin"] = px
                cur_v["prix_haut"] = max(cur_v["prix_haut"], px)
                cur_v["prix_bas"] = min(cur_v["prix_bas"], px)
                cur_v["cumul_qte"] += dq
                cur_v["cumul_vol"] = round(cur_v["cumul_vol"] + dv, 3)
                cur_v["nb_ticks"] += 1
                cur_v["natures"][str(nat_op or "CONTINUATION")] += 1
                cur_v["ticks"].append({"h": str(hr), "px": px, "q": dq, "tag": "CONTINUATION"})

            last_sens = sens

        if cur_v is not None:
            vagues_val.append(cur_v)

        for vg in vagues_val:
            cmp_vg = round(vg["cumul_vol"] / vg["cumul_qte"], 3) if vg["cumul_qte"] > 0 else vg["prix_fin"]
            nat_dom = max(vg["natures"].items(), key=lambda x: x[1])[0] if vg["natures"] else "CONTINUATION"
            batch_vagues.append((
                seance_code, seance_iso, val, vg["vague_idx"], vg["sens"],
                vg["heure_deb"], vg["heure_fin"], vg["prix_deb"], vg["prix_fin"],
                vg["prix_haut"], vg["prix_bas"], vg["cumul_qte"], vg["cumul_vol"],
                cmp_vg, vg["nb_ticks"], nat_dom, json.dumps(vg["ticks"], ensure_ascii=False)
            ))

        vol_tot = q_a + q_v + q_n
        cap_tot = round(v_a + v_v + v_n, 3)
        tks_tot = t_a + t_v + t_n
        aggr_pct = round((q_a / max(1.0, q_a + q_v)) * 100.0, 2)
        h_deb_s = vagues_val[0]["heure_deb"] if vagues_val else "09:00:00"
        h_fin_s = vagues_val[-1]["heure_fin"] if vagues_val else "14:15:00"

        batch_cam.append((
            seance_code, seance_iso, val, h_deb_s, h_fin_s,
            q_a, v_a, round(v_a / q_a, 3) if q_a > 0 else 0.0, t_a,
            q_v, v_v, round(v_v / q_v, 3) if q_v > 0 else 0.0, t_v,
            q_n, v_n, round(v_n / q_n, 3) if q_n > 0 else 0.0, t_n,
            vol_tot, cap_tot, tks_tot, aggr_pct, len(vagues_val), now_str
        ))

    cur.executemany("UPDATE ticks_live SET alerte_volatilis = ? WHERE rowid = ?", ticks_updates)

    cur.executemany("""
        INSERT INTO vagues_polygonales (
            seance, seance_iso, valeur, vague_idx, sens, heure_deb, heure_fin,
            prix_deb, prix_fin, prix_haut, prix_bas, cumul_qte, cumul_vol,
            cmp_vague, nb_ticks, nature_dominante, sommets_json
        ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
    """, batch_vagues)

    cur.executemany("""
        INSERT INTO stats_camembert_seance (
            seance, seance_iso, valeur, h_deb, h_fin,
            qte_ach, vol_ach, cmp_ach, ticks_ach,
            qte_ven, vol_ven, cmp_ven, ticks_ven,
            qte_neu, vol_neu, cmp_neu, ticks_neu,
            vol_total, cap_total, ticks_total, agressivite_ach_pct, nb_vagues, updated_at
        ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
    """, batch_cam)

    con.commit()
    con.close()
    return len(batch_vagues), len(batch_cam)
