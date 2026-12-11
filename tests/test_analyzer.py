import unittest
from scripts.analyze_sysmon import analyze

class AnalyzerTests(unittest.TestCase):
    def test_flags_browser_shell_child(self):
        events = [{"EventID":"1", "Image":r"C:\Windows\System32\cmd.exe",
                   "ParentImage":r"C:\Program Files\Google\Chrome\Application\chrome.exe"}]
        self.assertEqual(len(analyze(events)), 1)

    def test_ignores_normal_child(self):
        events = [{"EventID":"1", "Image":r"C:\Windows\System32\notepad.exe",
                   "ParentImage":r"C:\Windows\explorer.exe"}]
        self.assertEqual(len(analyze(events)), 0)

if __name__ == "__main__":
    unittest.main()
