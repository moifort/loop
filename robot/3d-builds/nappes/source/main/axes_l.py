import pickle
for a in pickle.load(open('axes.pkl','rb')):print(a[0],a[1],a[2],len(a[3]),a[4],a[3][0].round(1).tolist(),a[3][-1].round(1).tolist())
