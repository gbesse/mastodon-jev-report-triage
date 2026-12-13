import unittest
from app import adapt
class Contract(unittest.TestCase):
    def test_short_collection_reveals_individual_excerpt_truncation(self):
        event={'event':'report.created','object':{'id':'1','category':'other','comment':'',
               'rules':[],'statuses':[{'content':'a'*1201}]}}
        self.assertTrue(adapt(event)[2]['truncated'])
        event['object']['statuses'][0]['content']='a'*1200
        self.assertFalse(adapt(event)[2]['truncated'])
