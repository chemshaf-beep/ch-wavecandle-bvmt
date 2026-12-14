# -*- coding: utf-8 -*-
# ====================================================================================================
# OUTIL DEVELOPPEUR GENERAL : 4 ETAPES INDEPENDANTES (VERIFIER / CROISER / PRODUIRE CSV / SYNC SQLITE)
# ====================================================================================================
import os, io, csv, base64, sqlite3
import openpyxl
import lexique_bvmt as lx

COLS_42 = [
    "Ticker", "Heure_Marche", "Heure_Python", "Nature_Operation", "Delta_Qte", "Prix_Execution", "Delta_Vol",
    "T_Phase_Reglementaire", "T_Alerte_Volatilis", "T_Alerte_Seuil", "T_Graph_Flash",
    "T0_CMP", "T0_Etat", "T0_Qt_A", "T0_Achat", "T0_Vente", "T0_Qt_V", "T0_Cloture", "T0_CTO", "T0_VTO",
    "T0_Ouverture", "T0_Dernier", "T0_Var", "T0_CMP_Brut", "T0_Qte_Seance", "T0_Volume_Seance", "T0_Heure_Marche",
    "T1_Etat", "T1_Qt_A", "T1_Achat", "T1_Vente", "T1_Qt_V", "T1_Cloture", "T1_CTO", "T1_VTO",
    "T1_Ouverture", "T1_Dernier", "T1_Var", "T1_CMP", "T1_Qte_Seance", "T1_Volume_Seance", "Date_Seance"
]

def _fnum(v):
    if v is None: return 0.0
    s = str(v).strip().replace("\xa0", "").replace(" ", "").replace(",", ".")
    try: return float(s)
    except Exception: return 0.0

def _h_to_sec(h):
    if hasattr(h, "strftime"): h = h.strftime("%H:%M:%S")
    p = str(h or "09:00:00").strip().split(":")
    try: return int(p[0])*3600 + int(p[1])*60 + int(p[2][:2])
    except Exception: return 32400

def _norm_hms(h):
    if hasattr(h, "strftime"): return h.strftime("%H:%M:%S")
    s = str(h or "").strip()
    if len(s) == 5 and ":" in s: return s + ":00"
    return s[:8] if len(s) >= 8 else "09:00:00"

def _decode_b64_bytes(b64_str):
    if not b64_str: return b""
    if "," in b64_str and b64_str.startswith("data:"):
        b64_str = b64_str.split(",", 1)[1]
    return base64.b64decode(b64_str)

def reconcilier_depuis_fichiers(payload):
    date_in = str(payload.get("date") or "").strip()
    d8 = "".join(c for c in date_in if c.isdigit())
    if len(d8) != 8:
        return {"ok": False, "erreur": f"Date invalide ({date_in}). Format attendu : DD/MM/YYYY ou DDMMYYYY."}

    dfr = f"{d8[:2]}/{d8[2:4]}/{d8[4:8]}"
    diso = f"{d8[4:8]}-{d8[2:4]}-{d8[:2]}"
    mode = str(payload.get("mode") or "croiser").strip().lower()

    files_exec = payload.get("executions") or []
    files_syn  = payload.get("syntheses") or []
    files_car  = payload.get("carnets") or []
    files_oth  = payload.get("autres") or []

    # ETAPE 1 : VERIFIER (controle individuel de chaque fichier selectionne sans fusion)
    if mode == "verifier":
        audit_fichiers = []
        for grp, flist in [("Exécutions", files_exec), ("Synthèses", files_syn), ("Carnets", files_car), ("Autres/MAC", files_oth)]:
            for fobj in flist:
                fn = str(fobj.get("name") or "inconnu")
                b_raw = _decode_b64_bytes(fobj.get("b64"))
                if fn.lower().endswith(".xlsx"):
                    wb = openpyxl.load_workbook(io.BytesIO(b_raw), read_only=True, data_only=True)
                    shs = wb.sheetnames
                    n_lig = sum(wb[s].max_row or 0 for s in shs)
                    wb.close()
                    audit_fichiers.append(f"[{grp}] {fn} -> ✅ XLSX valide | Feuilles={shs} | ~{n_lig} lignes")
                else:
                    txt = b_raw.decode("utf-8-sig", errors="replace")
                    lines_raw = [l for l in txt.splitlines() if l.strip()]
                    hdr = lines_raw[0].split(";") if lines_raw else []
                    bad_cols = sum(1 for l in lines_raw[1:] if len(l.split(";")) != len(hdr))
                    seen_s, dups_i, bad_val = set(), 0, 0
                    for r in csv.DictReader(io.StringIO(txt), delimiter=";"):
                        tk = str(r.get("Ticker") or r.get("Valeur") or r.get(hdr[0] if hdr else "") or "").strip().upper()
                        hm = str(r.get("Heure_Marche") or r.get("Heure") or "").strip()
                        dq = _fnum(r.get("Delta_Qte") or r.get("Qté") or r.get("Quantité"))
                        px = _fnum(r.get("Prix_Execution") or r.get("Clôture") or r.get("Prix"))
                        if grp == "Exécutions" and (not tk or dq <= 0 or px <= 0):
                            bad_val += 1
                        sig = (tk, hm, round(dq, 2), round(px, 3))
                        if sig in seen_s and dq > 0: dups_i += 1
                        else: seen_s.add(sig)
                    stat_f = "✅ SAIN" if (bad_cols == 0 and bad_val == 0) else f"⚠️ {bad_cols} lig cols≠{len(hdr)}, {bad_val} lig invalides"
                    audit_fichiers.append(f"[{grp}] {fn} -> {stat_f} | {max(0, len(lines_raw)-1)} lignes | {len(hdr)} cols | Doublons internes={dups_i}")
        return {"ok": True, "mode": "verifier", "date_fr": dfr, "date_iso": diso, "audit_fichiers": audit_fichiers}

    out_bhr = os.path.join("Historique", "bourse_historique_reel", f"bourse_historique_reel_{d8}.csv")
    out_syn = os.path.join("Historique", "Synthese_cloture", f"synthese_cloture_reel_{d8}.csv")
    if mode == "sync_sqlite" and not files_exec and not files_oth and os.path.isfile(out_bhr):
        with open(out_bhr, "rb") as fb:
            files_exec = [{"name": os.path.basename(out_bhr), "b64": base64.b64encode(fb.read()).decode("ascii")}]

    carnet_by_tk = {}
    for fobj in files_car:
        raw_txt = _decode_b64_bytes(fobj.get("b64")).decode("utf-8-sig", errors="replace")
        for r in csv.DictReader(io.StringIO(raw_txt), delimiter=";"):
            tk = str(r.get("Valeur") or r.get("Ticker") or "").strip().upper()
            if not tk: continue
            hm = _norm_hms(r.get("Heure") or r.get("Heure_Python") or "08:30:00")
            carnet_by_tk.setdefault(tk, []).append((
                _h_to_sec(hm), _fnum(r.get("Prev_Achat")) or _fnum(r.get("Achat")),
                _fnum(r.get("Prev_Vente")) or _fnum(r.get("Vente")),
                _fnum(r.get("Achat")), _fnum(r.get("Vente")), str(r.get("Etat") or "")
            ))
    for tk in carnet_by_tk:
        carnet_by_tk[tk].sort(key=lambda x: x[0])

    def _carnet_at(tk, sec):
        lst = carnet_by_tk.get(tk)
        if not lst: return (0.0, 0.0, "")
        best = lst[0]
        for it in lst:
            if it[0] <= sec + 1: best = it
            else: break
        if abs(best[0] - sec) <= 1 and best[1] > 0 and best[2] > 0:
            return (best[1], best[2], best[5])
        return (best[3] or best[1], best[4] or best[2], best[5])

    raw_execs = []
    for fobj in files_exec:
        fname = str(fobj.get("name") or "exec.csv")
        raw_txt = _decode_b64_bytes(fobj.get("b64")).decode("utf-8-sig", errors="replace")
        for r in csv.DictReader(io.StringIO(raw_txt), delimiter=";"):
            tk = str(r.get("Ticker") or "").strip().upper()
            hm = _norm_hms(r.get("Heure_Marche"))
            dq, px, qs = _fnum(r.get("Delta_Qte")), _fnum(r.get("Prix_Execution")), _fnum(r.get("T0_Qte_Seance"))
            if not tk or dq <= 0 or px <= 0: continue
            d = {c: str(r.get(c) or "").strip() for c in COLS_42}
            d.update({"Ticker": tk, "Heure_Marche": hm, "Date_Seance": dfr,
                      "_src": fname, "_sec": _h_to_sec(hm), "_dq": dq, "_px": px, "_qs": qs})
            raw_execs.append(d)

    for fobj in files_oth:
        fname = str(fobj.get("name") or "autre")
        b_data = _decode_b64_bytes(fobj.get("b64"))
        if fname.lower().endswith(".xlsx"):
            wb = openpyxl.load_workbook(io.BytesIO(b_data), read_only=True, data_only=True)
            m580_ba = {}
            if "Marche_580" in wb.sheetnames:
                for r in list(wb["Marche_580"].iter_rows(values_only=True))[1:]:
                    if r and len(r) > 13 and r[2]:
                        m580_ba[str(r[2]).strip().upper()] = (_fnum(r[9]), _fnum(r[10]))
            sheet_ticks = "Intraday_Ticks" if "Intraday_Ticks" in wb.sheetnames else wb.sheetnames[0]
            for r in list(wb[sheet_ticks].iter_rows(values_only=True))[1:]:
                if not r or len(r) < 6: continue
                lib = str(r[1] or r[0] or "").strip().upper()
                if not lib: continue
                hm, px, dq = _norm_hms(r[2]), _fnum(r[3]), _fnum(r[5])
                dv = _fnum(r[6]) if len(r) > 6 else round(dq * px, 3)
                if dq <= 0 or px <= 0: continue
                b_ref, a_ref = m580_ba.get(lib, (0.0, 0.0))
                d = {c: "" for c in COLS_42}
                d.update({
                    "Ticker": lib, "Heure_Marche": hm, "Heure_Python": hm,
                    "Delta_Qte": str(int(dq)) if dq == int(dq) else f"{dq:.2f}",
                    "Prix_Execution": f"{px:.3f}".rstrip("0").rstrip("."),
                    "Delta_Vol": f"{dv:.2f}",
                    "T_Phase_Reglementaire": lx.normaliser_phase_reglementaire("Seance ordinaire (Negociation)"),
                    "T0_Achat": str(b_ref) if b_ref > 0 else "",
                    "T0_Vente": str(a_ref) if a_ref > 0 else "",
                    "Date_Seance": dfr,
                    "_src": fname, "_sec": _h_to_sec(hm), "_dq": dq, "_px": px, "_qs": 0.0
                })
                raw_execs.append(d)
            wb.close()
        else:
            raw_txt = b_data.decode("utf-8-sig", errors="replace")
            for r in csv.DictReader(io.StringIO(raw_txt), delimiter=";"):
                tk = str(r.get("Ticker") or r.get("Valeur") or "").strip().upper()
                hm = _norm_hms(r.get("Heure_Marche") or r.get("Heure"))
                dq = _fnum(r.get("Delta_Qte") or r.get("Quantite") or r.get("Quantité"))
                px = _fnum(r.get("Prix_Execution") or r.get("Cours") or r.get("Prix"))
                if not tk or dq <= 0 or px <= 0: continue
                d = {c: str(r.get(c) or "").strip() for c in COLS_42}
                d.update({"Ticker": tk, "Heure_Marche": hm, "Date_Seance": dfr,
                          "_src": fname, "_sec": _h_to_sec(hm), "_dq": dq, "_px": px, "_qs": _fnum(r.get("T0_Qte_Seance"))})
                raw_execs.append(d)

    if not raw_execs:
        return {"ok": False, "erreur": "Aucune transaction valide trouvée dans les fichiers sélectionnés."}

    raw_execs.sort(key=lambda x: (x["Ticker"], x["_qs"] if x["_qs"] > 0 else 9e12, x["_sec"]))
    clean_by_tk, doublons_elimines = {}, 0
    for d in raw_execs:
        lst = clean_by_tk.setdefault(d["Ticker"], [])
        is_dup = any(
            (d["_qs"] > 0 and p["_qs"] > 0 and abs(d["_qs"] - p["_qs"]) < 0.01) or
            (abs(d["_sec"] - p["_sec"]) <= 1 and abs(d["_dq"] - p["_dq"]) < 0.01 and abs(d["_px"] - p["_px"]) < 0.001)
            for p in lst
        )
        if is_dup: doublons_elimines += 1
        else: lst.append(d)

    final_rows, stats = [], {}
    for tk in sorted(clean_by_tk.keys()):
        tlist = sorted(clean_by_tk[tk], key=lambda x: (x["_sec"], x["_qs"]))
        prev_px = 0.0
        st = stats.setdefault(tk, {"qte": 0.0, "vol": 0.0, "qa": 0.0, "va": 0.0, "ta": 0, "qv": 0.0, "vv": 0.0, "tv": 0, "qn": 0.0, "vn": 0.0, "open": 0.0, "high": 0.0, "low": 9e9, "close": 0.0})
        for d in tlist:
            px, dq = d["_px"], d["_dq"]
            dv = _fnum(d.get("Delta_Vol")) or round(dq * px, 3)
            bc, ac, ec = _carnet_at(tk, d["_sec"])
            be = bc if bc > 0 else _fnum(d.get("T0_Achat"))
            ae = ac if ac > 0 else _fnum(d.get("T0_Vente"))
            nat = lx.normaliser_nature_execution(
                "" if (be > 0 and ae >= be) else d.get("Nature_Operation"),
                prix_exec=px, prix_ref=prev_px, bid=be, ask=ae
            )
            d["Nature_Operation"] = nat
            d["T_Phase_Reglementaire"] = lx.normaliser_phase_reglementaire(d.get("T_Phase_Reglementaire") or ec)
            if be > 0 and not d.get("T0_Achat"): d["T0_Achat"] = str(be)
            if ae > 0 and not d.get("T0_Vente"): d["T0_Vente"] = str(ae)
            d["Delta_Qte"] = str(int(dq)) if dq == int(dq) else f"{dq:.2f}"
            d["Prix_Execution"] = f"{px:.3f}".rstrip("0").rstrip(".")
            d["Delta_Vol"] = f"{dv:.2f}"
            if st["open"] == 0.0: st["open"] = px
            st["high"] = max(st["high"], px); st["low"] = min(st["low"], px); st["close"] = px
            st["qte"] += dq; st["vol"] += dv
            if nat == "ACHAT": st["qa"] += dq; st["va"] += dv; st["ta"] += 1
            elif nat == "VENTE": st["qv"] += dq; st["vv"] += dv; st["tv"] += 1
            else: st["qn"] += dq; st["vn"] += dv
            prev_px = px
            final_rows.append(d)

    final_rows.sort(key=lambda x: (x["Heure_Marche"], x["Ticker"]))

    syn_headers, syn_rows_map = [], {}
    for fobj in files_syn:
        raw_txt = _decode_b64_bytes(fobj.get("b64")).decode("utf-8-sig", errors="replace")
        rd = csv.DictReader(io.StringIO(raw_txt), delimiter=";")
        if rd.fieldnames and not syn_headers: syn_headers = list(rd.fieldnames)
        if rd.fieldnames:
            c0 = rd.fieldnames[0]
            for r in rd:
                tk = str(r.get(c0) or "").strip().upper()
                if tk: syn_rows_map[tk] = dict(r)

    ecarts_syn = []
    for tk, st in sorted(stats.items()):
        if tk in syn_rows_map:
            q_syn = _fnum(syn_rows_map[tk].get("Qté") or syn_rows_map[tk].get("Volume"))
            if abs(st["qte"] - q_syn) > 0.5:
                ecarts_syn.append({"valeur": tk, "reconcilie": int(round(st["qte"])), "synthese_brute": int(round(q_syn))})

    fichiers_gen = []
    if mode == "produire_csv":
        os.makedirs(os.path.dirname(out_bhr), exist_ok=True)
        with open(out_bhr, "w", encoding="utf-8", newline="") as fo:
            wr = csv.DictWriter(fo, fieldnames=COLS_42, delimiter=";", extrasaction="ignore")
            wr.writeheader()
            wr.writerows(final_rows)
        fichiers_gen.append(out_bhr)

        if syn_headers and syn_rows_map:
            os.makedirs(os.path.dirname(out_syn), exist_ok=True)
            for tk, rs in syn_rows_map.items():
                if tk in stats:
                    st = stats[tk]
                    if "Ouverture" in rs: rs["Ouverture"] = f"{st['open']:.3f}".rstrip("0").rstrip(".")
                    if "P. Haut"   in rs: rs["P. Haut"]   = f"{st['high']:.3f}".rstrip("0").rstrip(".")
                    if "P. Bas"    in rs: rs["P. Bas"]    = f"{st['low']:.3f}".rstrip("0").rstrip(".")
                    if "Clôture"   in rs: rs["Clôture"]   = f"{st['close']:.3f}".rstrip("0").rstrip(".")
                    if "Dernier"   in rs: rs["Dernier"]   = f"{st['close']:.3f}".rstrip("0").rstrip(".")
                    if "Qté"       in rs: rs["Qté"]       = str(int(round(st["qte"])))
                    if "Volume"    in rs: rs["Volume"]    = f"{st['vol']:.2f}"
                    if "CMP"       in rs and st["qte"] > 0: rs["CMP"] = f"{(st['vol']/st['qte']):.3f}"
                    if "Cumul_Qte_Achat" in rs: rs["Cumul_Qte_Achat"] = str(int(round(st["qa"])))
                    if "Cumul_Vol_Achat" in rs: rs["Cumul_Vol_Achat"] = f"{st['va']:.2f}"
                    if "Cumul_Qte_Vente" in rs: rs["Cumul_Qte_Vente"] = str(int(round(st["qv"])))
                    if "Cumul_Vol_Vente" in rs: rs["Cumul_Vol_Vente"] = f"{st['vv']:.2f}"
                    if "Diff_Qte_Nette"  in rs: rs["Diff_Qte_Nette"]  = str(int(round(st["qa"] - st["qv"])))
                    if "Diff_Vol_Nette"  in rs: rs["Diff_Vol_Nette"]  = f"{(st['va'] - st['vv']):.2f}"
            with open(out_syn, "w", encoding="utf-8", newline="") as fso:
                wr = csv.DictWriter(fso, fieldnames=syn_headers, delimiter=";")
                wr.writeheader()
                wr.writerows([syn_rows_map[k] for k in sorted(syn_rows_map.keys())])
            fichiers_gen.append(out_syn)

    db_synced = False
    if mode == "sync_sqlite":
        db_fp = os.path.join("Historique", "bvmt_live.db")
        if os.path.isfile(db_fp):
            con = sqlite3.connect(db_fp)
            con.execute("DELETE FROM ticks_live WHERE seance_iso=?", (diso,))
            ins_t = []
            for tk, st in stats.items():
                qc = vc = 0.0
                for idx_i, d in enumerate(clean_by_tk[tk], 1):
                    dq, px, dv = d["_dq"], d["_px"], _fnum(d["Delta_Vol"])
                    qc += dq; vc += dv
                    ins_t.append((d8, diso, tk, idx_i, d["Heure_Marche"], px, 0.0, qc, dq, vc, d["Nature_Operation"]))
                con.execute(
                    """UPDATE synthese_cloture
                       SET ouverture=?, plus_haut=?, plus_bas=?, cloture=?, volume=?, capitaux=?,
                           qte_ach=?, vol_ach=?, ticks_ach=?, qte_ven=?, vol_ven=?, ticks_ven=?, qte_neu=?, vol_neu=?
                       WHERE seance_iso=? AND UPPER(valeur)=?""",
                    (st["open"], st["high"], st["low"], st["close"], st["qte"], st["vol"],
                     st["qa"], st["va"], st["ta"], st["qv"], st["vv"], st["tv"], st["qn"], st["vn"], diso, tk)
                )
            con.executemany(
                "INSERT INTO ticks_live (seance, seance_iso, valeur, idx, heure, cours, variation, qte_seance, delta_qte, capitaux, statut) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                ins_t
            )
            con.commit()
            con.execute("PRAGMA wal_checkpoint(TRUNCATE);")
            con.close()
            db_synced = True

    tot_qte = sum(s["qte"] for s in stats.values())
    top_valeurs = sorted(
        [{"valeur": tk, "qte": int(round(s["qte"])), "achat": int(round(s["qa"])), "vente": int(round(s["qv"])), "ticks": s["ta"]+s["tv"]} for tk, s in stats.items()],
        key=lambda x: x["qte"], reverse=True
    )[:15]

    return {
        "ok": True, "mode": mode, "date_fr": dfr, "date_iso": diso,
        "nb_fichiers": {"executions": len(files_exec), "syntheses": len(files_syn), "carnets": len(files_car), "autres": len(files_oth)},
        "transactions_uniques": len(final_rows), "doublons_elimines": doublons_elimines,
        "volume_actions_total": int(round(tot_qte)), "ecarts_synthese": ecarts_syn[:15],
        "db_synced": db_synced, "fichiers_generes": fichiers_gen, "top_valeurs": top_valeurs
    }
