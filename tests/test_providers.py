import os,sys,unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from providers import credentials,configured,model_id,token_rates
class Providers(unittest.TestCase):
    def test_groq(self):
        with patch.dict(os.environ,{"AI_PROVIDER":"groq","GROQ_API_KEY":"mock","OPENAI_API_KEY":"other"},clear=True):
            self.assertEqual(credentials()[0],"mock")
            self.assertIn("api.groq.com",credentials()[1])
            self.assertEqual(model_id(),"openai/gpt-oss-20b")
            self.assertEqual(token_rates(),(0,0))
    def test_no_paid_fallback(self):
        with patch.dict(os.environ,{"AI_PROVIDER":"groq","OPENAI_API_KEY":"other"},clear=True):
            self.assertFalse(configured())
    def test_openai_compatibility(self):
        with patch.dict(os.environ,{"OPENAI_API_KEY":"mock","OPENAI_MODEL":"model-a"},clear=True):
            self.assertTrue(configured());self.assertEqual(model_id(),"model-a")
    def test_unknown_provider(self):
        with patch.dict(os.environ,{"AI_PROVIDER":"unknown"},clear=True):
            with self.assertRaises(ValueError):credentials()
if __name__=="__main__":unittest.main(verbosity=2)
