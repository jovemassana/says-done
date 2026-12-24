"""python -m unittest discover tests   (no AI and no internet needed)"""
import sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from done import answer, load, marked

B = {"members": (["code", "name", "paid"], {"M1": {"code": "M1", "name": "Ada, B.", "paid": "no"}, "M2": {"code": "M2", "name": "Bo", "paid": "no"}, "M3": {"code": "M3", "name": "Cy", "paid": "yes"}})}
def now(**change):
    rows = {k: {**r, **change.get(k, {})} for k, r in B["members"][1].items() if change.get(k, {}) is not None}
    rows.update({k: v for k, v in change.items() if v and k not in rows}); return {"members": (B["members"][0], rows)}

class Marks(unittest.TestCase):
    def test_nothing_changed(self): self.assertEqual(marked(B, B)[1], 0)
    def test_changed_cell_shows_old_and_new(self):
        text, n = marked(B, now(M1={"paid": "yes"})); self.assertEqual(n, 1); self.assertIn('CHANGED  M1,"Ada, B.",no   ==> paid: "no" -> "yes"', text)
    def test_unchanged_row_is_shown_without_a_mark(self): self.assertIn("\n         M2,Bo,no\n", marked(B, now(M1={"paid": "yes"}))[0])
    def test_gone(self): text, n = marked(B, now(M2=None)); self.assertEqual(n, 1); self.assertIn("GONE     M2,Bo,no", text)
    def test_new(self): text, n = marked(B, now(M4={"code": "M4", "name": "Di", "paid": ""})); self.assertEqual(n, 1); self.assertIn("NEW      M4,Di,", text)
    def test_new_column(self): text, n = marked(B, {"members": (["code", "name", "paid", "vip"], {k: {**r, "vip": "x"} for k, r in B["members"][1].items()})}); self.assertEqual(n, 4); self.assertIn("NEW      the whole column vip", text)
    def test_empty_new_column(self): self.assertEqual(marked(B, {"members": (["code", "name", "paid", "vip"], B["members"][1])})[1], 1)
    def test_column_gone(self): self.assertIn("GONE     the whole column paid", marked(B, {"members": (["code", "name"], {k: {"code": k, "name": r["name"]} for k, r in B["members"][1].items()})})[0])
    def test_whole_list_gone(self): self.assertEqual(marked(B, {})[1], 3)
    def test_whole_list_new(self): self.assertEqual(marked({}, B)[1], 3)

class Answer(unittest.TestCase):
    def test_no_change_needs_no_ai(self): self.assertEqual(answer("x", B, B, None)["answer"], "NOT DONE")
    def test_reads_the_last_json(self): self.assertEqual(answer("x", B, now(M1={"paid": "yes"}), lambda t: 'first {"a": 1} then\n{"answer": "NOT DONE", "wrong": ["M2: still no"]}')["wrong"], ["M2: still no"])
    def test_no_clear_answer_is_never_done(self): self.assertEqual(answer("x", B, now(M2=None), lambda t: "looks fine to me")["answer"], "CANNOT TELL")
    def two(self, *texts): it = iter(texts); return answer("x", B, now(M1={"paid": "yes"}), lambda t: next(it))
    def test_a_complaint_that_falls_needs_a_fresh_done(self): self.assertEqual(self.two('{"answer": "NOT DONE", "wrong": ["M2"]}', '{"answer": "WRONG", "stand": []}', '{"answer": "DONE"}')["answer"], "DONE")
    def test_no_agreement_is_cannot_tell(self): self.assertEqual(self.two('{"answer": "NOT DONE", "wrong": ["M2"]}', '{"answer": "WRONG", "stand": []}', '{"answer": "NOT DONE", "wrong": ["M3"]}')["answer"], "CANNOT TELL")
    def test_only_the_proven_complaints_stay(self): self.assertEqual(self.two('{"answer": "NOT DONE", "wrong": ["M2", "M3"]}', '{"answer": "RIGHT", "stand": [2]}')["wrong"], ["M3"])
    def test_unreadable_proof_keeps_the_complaint(self): self.assertEqual(self.two('{"answer": "NOT DONE", "wrong": ["M2"]}', 'hm')["answer"], "NOT DONE")
    def test_other_word_is_never_done(self): self.assertEqual(answer("x", B, now(M2=None), lambda t: '{"answer": "PROBABLY"}')["answer"], "CANNOT TELL")
    def test_request_with_braces(self): self.assertEqual(answer("set {x}", B, now(M2=None), lambda t: '{"answer": "DONE"}' if "set {x}" in t else "")["answer"], "DONE")

class Load(unittest.TestCase):
    def put(self, text):
        d = tempfile.mkdtemp(); (Path(d)/"members.csv").write_text(text, "utf-8"); return d
    def test_folder(self): self.assertEqual(load(self.put("code,name\nM1,Ada\n"))["members"][1]["M1"]["name"], "Ada")
    def test_semicolons(self): self.assertEqual(load(self.put("code;name\nM1;Ada, B.\n"))["members"][1]["M1"]["name"], "Ada, B.")
    def test_older_excel(self): d = Path(self.put("")); (d/"members.csv").write_bytes("code;name\nM1;José\n".encode("cp1252")); self.assertEqual(load(d)["members"][1]["M1"]["name"], "José")
    def test_no_check_is_not_not_done(self):
        import subprocess
        self.assertEqual(subprocess.run([sys.executable, str(Path(__file__).resolve().parent.parent/"done.py"), "nowhere.csv", "nowhere.csv", "x"], capture_output=True).returncode, 3)
    def test_repeated_code_stops(self): self.assertRaises(ValueError, load, self.put("code,name\nM1,Ada\nM1,Bo\n"))
    def test_empty_folder_stops(self): self.assertRaises(ValueError, load, tempfile.mkdtemp())

class Exam(unittest.TestCase):
    def test_the_table_in_the_readme(self):
        import exam
        t = {n: c for n, c, _ in exam.table()}
        self.assertEqual(t["says-done"], dict(caught=70, doubt=2, missed=0, good=36, alarm=0)); self.assertEqual(t["just compare the lists"], dict(caught=67, doubt=0, missed=5, good=36, alarm=0))
    def test_every_job_has_a_change_and_every_fault_is_real(self):
        import exam
        J = exam.jobs(); self.assertEqual(len(J), 108)
        for j in J.values():
            self.assertGreater(marked(j["before"], j["after"])[1], 0)
            if j["fault"]: self.assertNotEqual(marked(J[j["request"] + "-good"]["after"], j["after"])[1], 0, j["id"])
    def test_what_the_ai_said(self):
        import exam
        bad = [r for r in exam.read(exam.E/"what_the_ai_said.jsonl") if not r["really_done"]]; self.assertEqual((len(bad), sum(r["says_everything_is_done"] for r in bad)), (61, 43))

if __name__ == "__main__": unittest.main()
