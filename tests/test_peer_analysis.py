from __future__ import annotations
import copy
import csv
import unittest
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
from src.peer_analysis import (
    DATA, REVIEW_DATE, basis_points, percentage_points,
    load_funds, calculate_peer_stats, evaluate_fund, evaluate_all, write_outputs,
)

class PeerAnalysisTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.funds = load_funds(DATA)
        cls.results, cls.peers = evaluate_all(cls.funds)

    def test_dataset_has_twelve_unique_ids(self):
        self.assertEqual(len(self.funds), 12)
        self.assertEqual(len({f['fund_id'] for f in self.funds}), 12)

    def test_three_peer_groups(self):
        self.assertEqual(set(self.peers), {'US Equity','Global Equity','Core Bond'})

    def test_four_funds_per_group(self):
        self.assertTrue(all(v['count'] == 4 for v in self.peers.values()))

    def test_vehicle_mix(self):
        counts = {v: sum(f['vehicle']==v for f in self.funds) for v in ('ETF','Mutual Fund','Closed-End Fund')}
        self.assertEqual(counts, {'ETF':3,'Mutual Fund':6,'Closed-End Fund':3})

    def test_fee_aggregation(self):
        row = next(r for r in self.results if r['fund_id']=='EQ-02')
        self.assertAlmostEqual(row['fee_component_total_pct'], 0.0076)
        self.assertAlmostEqual(row['reported_fee_pct'], 0.0076)

    def test_peer_average(self):
        value = (0.0019+0.0076+0.0100+0.0092)/4
        self.assertAlmostEqual(self.peers['US Equity']['average_expense_ratio_pct'],value)

    def test_fee_gap_detected(self):
        row = next(r for r in self.results if r['fund_id']=='BD-03')
        self.assertEqual(row['fee_difference_bps'], 10.0)
        self.assertEqual(row['control_status'],'REVIEW')

    def test_missing_benchmark_detected(self):
        row = next(r for r in self.results if r['fund_id']=='GL-04')
        self.assertIsNone(row['excess_return_1y_pp'])
        self.assertIn('One-year benchmark return unavailable',row['issues'])

    def test_stale_record_detected(self):
        row = next(r for r in self.results if r['fund_id']=='BD-04')
        self.assertGreater(row['record_age_days'],120)

    def test_no_false_positive(self):
        row = next(r for r in self.results if r['fund_id']=='EQ-01')
        self.assertEqual(row['control_status'],'CLEAR')

    def test_cef_discount(self):
        row = next(r for r in self.results if r['fund_id']=='EQ-03')
        self.assertAlmostEqual(row['cef_premium_discount_pct'],14.4/15.2-1)

    def test_cef_missing_price_flagged(self):
        item = copy.deepcopy(next(f for f in self.funds if f['fund_id']=='EQ-03'))
        item['market_price_usd']=None
        result=evaluate_fund(item,self.peers)
        self.assertIn('Closed-end fund NAV / market-price data incomplete',result['issues'])

    def test_negative_fee_rejected(self):
        item=copy.deepcopy(self.funds[0]);item['advisory_fee_pct']=-0.01
        with self.assertRaises(ValueError):evaluate_fund(item,self.peers)

    def test_future_date_rejected(self):
        item=copy.deepcopy(self.funds[0]);item['data_as_of']=date(2026,10,1)
        with self.assertRaises(ValueError):evaluate_fund(item,self.peers)

    def test_return_alpha_in_percentage_points(self):
        row = next(r for r in self.results if r['fund_id']=='EQ-02')
        self.assertAlmostEqual(row['excess_return_1y_pp'], -2.3)

    def test_duplicate_ids_rejected(self):
        with TemporaryDirectory() as tmp:
            p=Path(tmp)/'sample.csv'
            with DATA.open(encoding='utf-8') as f: content=f.read().splitlines()
            p.write_text('\n'.join(content+[content[1]])+'\n',encoding='utf-8')
            with self.assertRaises(ValueError):load_funds(p)

    def test_report_outputs(self):
        with TemporaryDirectory() as tmp:
            write_outputs(self.results,self.peers,Path(tmp))
            with (Path(tmp)/'peer_comparison.csv').open(encoding='utf-8') as file:
                rows=list(csv.DictReader(file))
            self.assertEqual(len(rows),12)
            self.assertTrue((Path(tmp)/'review_log.csv').is_file())

    def test_three_expected_review_funds(self):
        self.assertEqual({r['fund_id'] for r in self.results if r['control_status']=='REVIEW'}, {'GL-04','BD-03','BD-04'})

    def test_report_coverage_and_groups_are_data_driven(self):
        with TemporaryDirectory() as tmp:
            rows=self.results[:1]
            peer_group=rows[0]['peer_group']
            write_outputs(rows,{peer_group:self.peers[peer_group]},Path(tmp))
            report=(Path(tmp)/'peer_review_summary.md').read_text(encoding='utf-8')
            self.assertIn('**Coverage:** 1 fund record across 1 investment peer group',report)
            self.assertNotIn('**Coverage:** 12 fund records',report)


if __name__=='__main__':unittest.main()
