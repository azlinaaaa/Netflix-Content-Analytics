import unittest
import pandas as pd


def read(name):
    return pd.read_csv(f"results/{name}.csv")


class Portfolio(unittest.TestCase):
    def test_grain(self):
        t = read("titles")
        self.assertEqual(len(t),8807)
        self.assertTrue(t.show_id.is_unique)
        self.assertEqual(t.loc[t.show_id=="s1468","title"].item(),"Unknown")
        self.assertEqual(t.added_on.isna().sum(),10)

    def test_bridges(self):
        for name in ("countries","genres","directors","actors"):
            b = read(name)
            self.assertFalse(b.duplicated(["show_id","label"]).any())
            self.assertTrue(b.show_id.isin(read("titles").show_id).all())
            self.assertTrue((b.groupby("show_id").weight.sum()-1).abs().lt(1e-8).all())

    def test_units(self):
        t = read("titles")
        self.assertTrue((t.minutes.notna()==t.kind.eq("Movie")).all())
        self.assertTrue((t.seasons.notna()==t.kind.eq("TV Show")).all())
        self.assertEqual(t.maturity.isna().sum(),7)
        self.assertEqual(len(read("repairs")),3)

    def test_periods(self):
        self.assertEqual(read("comparable").groupby("added_year").additions.sum().tolist(),[1340,1363,1498])
        self.assertEqual(read("annual").additions.sum(),8797)
        self.assertTrue(pd.isna(read("annual").iloc[-1].yoy_pct))
        self.assertEqual(len(read("monthly")),80)

    def test_retrieval(self):
        n = read("neighbors")
        self.assertEqual(n.seed.nunique(),8807)
        self.assertTrue(n.groupby("seed").match.nunique().eq(5).all())
        self.assertTrue(n.seed.ne(n.match).all())
        self.assertTrue(n.cosine.between(0,1).all())
        self.assertEqual(read("segments")["size"].sum(),8807)

    def test_holdout(self):
        queue = read("editorial_review").merge(read("titles"),on="show_id")
        self.assertEqual(len(queue),25)
        self.assertTrue(queue.added_year.eq(2020).all())
        self.assertFalse(queue.tagged.any())
        self.assertTrue(queue.kind.eq("Movie").all())
