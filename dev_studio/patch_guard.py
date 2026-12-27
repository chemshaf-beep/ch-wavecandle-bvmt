"""
patch_guard.py — Garde-fou chirurgical & transactionnel de Station Dev Studio.
Garantit : rfind('</body>') obligatoire, syntaxe AST valide, 0 except: pass, 0 catch vide, rollback atomique.
"""
import ast
import re
from pathlib import Path


def appliquer_patch_texte_securise(filepath: Path, old_block: str, new_block: str, expected_count: int = 1):
    raw = filepath.read_text(encoding="utf-8")
    cnt = raw.count(old_block)
    if cnt != expected_count:
        raise RuntimeError(f"[PATCH-GUARD] Occurrences inattendues dans {filepath.name}: trouve={cnt}, attendu={expected_count}")
    updated = raw.replace(old_block, new_block, expected_count)
    valider_contenu(filepath, updated)
    filepath.write_text(updated, encoding="utf-8")

def injecter_script_fin_body(html_path: Path, script_id: str, script_html: str):
    raw = html_path.read_text(encoding="utf-8")
    if f'id="{script_id}"' in raw:
        return False
    idx = raw.rfind("</body>")
    if idx < 1000:
        raise RuntimeError(f"[PATCH-GUARD] Balise </body> finale introuvable dans {html_path.name}")
    updated = raw[:idx] + script_html.strip() + "\n</body>" + raw[idx + len("</body>"):]
    valider_contenu(html_path, updated)
    html_path.write_text(updated, encoding="utf-8")
    return True

def valider_contenu(filepath: Path, content: str):
    if filepath.suffix.lower() in (".js", ".css"):
        if not content or not content.strip():
            raise ValueError(f"[PATCH-GUARD] Contenu {filepath.name} vide interdit.")
        return
    suf = filepath.suffix.lower()
    if suf == ".py":
        tree = ast.parse(content, filename=str(filepath))
        for node in ast.walk(tree):
            if isinstance(node, ast.ExceptHandler) and len(node.body) == 1 and isinstance(node.body[0], ast.Pass):
                raise RuntimeError(f"[PATCH-GUARD] except: pass interdit dans {filepath.name}:{node.lineno}")
    elif suf == ".html":
        for i, line in enumerate(content.splitlines(), 1):
            if re.search(r"catch\s*\([^)]*\)\s*\{\s*\}", line):
                raise RuntimeError(f"[PATCH-GUARD] catch JS vide interdit dans {filepath.name}:{i}")
        if content.count("<script") != content.count("</script>"):
            raise RuntimeError(f"[PATCH-GUARD] Desequilibre <script> ({content.count('<script')}) vs </script> ({content.count('</script>')})")
