"""Text retrieval with genre labels held out for an offline proxy test."""
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.cluster import KMeans
from sklearn.preprocessing import MultiLabelBinarizer, normalize
from sklearn.metrics import silhouette_score, adjusted_rand_score
from threadpoolctl import threadpool_limits


def discover(d):
    docs = TfidfVectorizer(stop_words="english",min_df=2,sublinear_tf=True).fit_transform(d.description)
    tags = d.listed_in.str.split(", ").map(set).tolist()
    rng = np.random.default_rng(42)
    neighbors, scores, control = [], [], []
    ids = np.arange(len(d))
    for start in range(0,len(d),128):
        batch = (docs[start:start+128] @ docs.T).toarray()
        for i,row in enumerate(batch,start):
            row[i] = -1
            best = np.argsort(-row,kind="stable")[:5]
            neighbors.append(best)
            scores.append(row[best])
            sample = rng.choice(len(d)-1,5,replace=False)
            control.append(sample+(sample>=i))
    records = []
    for label,items in [("Synopsis TF-IDF",neighbors),("Random",control)]:
        hits = [sum(bool(tags[i]&tags[j]) for j in choices)/5 for i,choices in enumerate(items)]
        distinct = len(np.unique(items))
        records.append([label,np.mean(hits),distinct/len(ids),distinct])
    pd.DataFrame(records,columns=["method","genre_overlap_at_5","coverage","unique_suggestions"]).to_csv(
        "results/benchmark.csv",index=False)
    pd.DataFrame({"seed":np.repeat(d.show_id.to_numpy(),5),"match":d.show_id.to_numpy()[np.ravel(neighbors)],
                  "cosine":np.ravel(scores).round(5)}).to_csv("results/neighbors.csv",index=False)
    features = normalize(MultiLabelBinarizer().fit_transform(tags))
    models = []
    with threadpool_limits(limits=1):
        for k in [4,6,8,10]:
            a,b = [KMeans(n_clusters=k,n_init=10,random_state=s).fit_predict(features) for s in [42,43]]
            models.append((k,silhouette_score(features,a,sample_size=2000,random_state=42),
                           adjusted_rand_score(a,b),a))
    pd.DataFrame([m[:3] for m in models],columns=["k","silhouette","stability_ari"]).to_csv(
        "results/clusters.csv",index=False)
    d["segment"] = max(models,key=lambda m:m[1])[3]+1
    profile = []
    for group,part in d.groupby("segment"):
        top = part.listed_in.str.split(", ").explode().value_counts().head(3)
        profile.append([group,len(part),", ".join(top.index)])
    pd.DataFrame(profile,columns=["segment","size","frequent_tags"]).to_csv("results/segments.csv",index=False)
