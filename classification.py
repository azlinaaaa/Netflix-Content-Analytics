"""Screen movie descriptions for documentary tags with a temporal holdout."""
import pandas as pd
from sklearn.pipeline import make_pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.dummy import DummyClassifier
from sklearn.metrics import average_precision_score, precision_score, recall_score, f1_score

d = pd.read_csv("data/netflix_titles.csv")
year = pd.to_datetime(d.date_added.str.strip(),format="%B %d, %Y").dt.year
movies = d.type.eq("Movie")
train = d[movies & year.lt(2020)]
test = d[movies & year.eq(2020)]
test = test[~test.description.isin(train.description)]


def labels(df):
    return df.listed_in.str.split(", ").map(lambda tags:"Documentaries" in tags)


rows = []
for model in [DummyClassifier(strategy="prior"), LogisticRegression(class_weight="balanced",max_iter=500)]:
    estimator = make_pipeline(TfidfVectorizer(min_df=2,stop_words="english"),model)
    estimator.fit(train.description,labels(train))
    score = estimator.predict_proba(test.description)[:,1]
    pred = score>=0.5
    truth = labels(test)
    rows.append([type(model).__name__,len(train),len(test),truth.sum(),average_precision_score(truth,score),
                 precision_score(truth,pred,zero_division=0),recall_score(truth,pred),f1_score(truth,pred)])
    if isinstance(model,LogisticRegression):
        review = test[["show_id","title"]].assign(score=score,tagged=truth)
        review[~truth].nlargest(25,"score").to_csv("results/editorial_review.csv",index=False)
pd.DataFrame(rows,columns=["model","training","holdout","positives","average_precision","precision","recall","f1"]).to_csv(
    "results/classification.csv",index=False)
