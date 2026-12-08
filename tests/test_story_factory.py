import sys, unittest, json, tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import story_factory

class StoryTests(unittest.TestCase):
    def test_original_story_structure(self):
        # Patch network discovery so the unit test is deterministic and offline.
        original=story_factory.fetch_trends
        story_factory.fetch_trends=lambda:["Roblox mystery gaming"]
        try:
            data=story_factory.create_story()
        finally:
            story_factory.fetch_trends=original
        self.assertTrue(data["title"].startswith("In This Town"))
        self.assertGreaterEqual(len(data["lines"]),6)
        self.assertIn(data["hero"],data["narration"])
        self.assertTrue(data["trend_signal"])
    def test_no_source_title_copied_as_script(self):
        original=story_factory.fetch_trends
        story_factory.fetch_trends=lambda:["A very specific trending video title"]
        try:
            data=story_factory.create_story()
        finally:
            story_factory.fetch_trends=original
        self.assertNotIn("A very specific trending video title",data["narration"])

if __name__=="__main__": unittest.main()
