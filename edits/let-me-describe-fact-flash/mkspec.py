import json
E,B,I='eyebrow','big','italic'
blocks=[
 (2.618,3.6,[(I,[("If",2.648),("this",2.788),("is",3.028),("you?",3.169)])]),
 (3.6,6.6,[(E,[("You",3.629),("spend",3.789)]),(B,[("HOURS",4.27)]),(I,[("a",4.83),("day",4.91),("through",5.411),("Goodwill",5.691),("bins.",6.131)])]),
 (15.309,17.6,[(E,[("figure",15.339),("out",15.699),("the",15.879),("right",16.039)]),(B,[("KEYWORDS",16.32)])]),
 (18.131,20.43,[(E,[("still",18.161),("not",18.602),("making",18.882),("any",19.382)]),(B,[("REAL",19.622),("MONEY.",19.923)])]),
 (22.595,23.93,[(I,[("Not",22.625),("because",22.845),("you're",23.165),("lazy.",23.346)])]),
 (25.709,27.9,[(E,[("you're",25.739),("traveling",25.959),("in",26.44),("the",26.56)]),(B,[("WRONG",26.72)]),(I,[("direction.",27.1)])]),
 (29.031,31.45,[(B,[("2027",29.061)]),(I,[("is",29.361),("going",29.461),("to",29.621),("be",29.702),("brutal.",29.942)])]),
 (35.095,39.95,[(E,[("same",35.125),("bins,",35.385)]),(E,[("same",36.946),("inventory,",37.306)]),(B,[("SAME",38.647)]),(I,[("keywords.",39.047)])]),
 (41.899,43.76,[(E,[("what",41.929),("if",42.269),("there's",42.449),("a",42.77)]),(B,[("BETTER",42.93),("WAY?",43.31)])]),
 (47.402,48.72,[(E,[("doing",47.432),("way",47.733)]),(B,[("LESS",47.993),("WORK",48.293)])]),
 (48.72,50.15,[(E,[("making",48.853),("way",49.193)]),(B,[("MORE",49.454),("MONEY.",49.674)])]),
 (51.165,53.3,[(E,[("sold",51.195),("over",51.435)]),(B,[("9M",51.615)]),(I,[("lbs",52.255),("of",52.575),("used",52.756),("clothing",52.936)])]),
 (53.3,55.6,[(E,[("started",53.536),("with",53.896),("a",54.056)]),(B,[("NEGATIVE",54.276)]),(I,[("bank",54.757),("account.",55.037)])]),
 (55.607,56.8,[(I,[("A",55.637),("baby",55.737),("on",56.118),("the",56.218),("way.",56.338)])]),
 (56.808,59.17,[(E,[("less",56.838),("than",57.05)]),(B,[("9",57.258),("MONTHS",57.578)]),(I,[("to",57.839),("get",57.979),("it",58.179),("all",58.359),("together.",58.519)])]),
 (59.53,62.5,[(E,[("ended",59.56),("up",59.84),("generating",59.98)]),(B,[("$500,000",60.68)]),(I,[("in",61.581),("a",61.75),("single",61.9),("year.",62.341)])]),
 (62.5,64.7,[(E,[("with",62.521),("absolutely",62.842)]),(B,[("NO",63.462),("MONEY",63.742)]),(I,[("upfront.",64.082)])]),
 (65.913,67.36,[(E,[("I",65.943),("made",66.084)]),(B,[("$500,000",66.504)])]),
 (67.354,70.24,[(E,[("and",67.384),("spent",67.684)]),(B,[("$0",68.485)]),(I,[("upfront.",69.546)])]),
 (71.957,73.42,[(E,[("I",71.987),("already",72.227),("made",72.567),("your",72.747)]),(B,[("FREE",72.908)]),(I,[("guide.",73.108)])]),
 (74.699,None,[(E,[("just",74.729),("comment",74.929)]),(B,[("GUIDE",75.609)])]),
]
spec={"source":"src/src.mov","transcript":"out/a.json","block_center_y":1390,"caption_y":1240,"zoom_anchor":[540,720],
 "word_fixes":{"lasted":"less than","grinding,":"grind,"},
 "music":"score.wav","music_db":-2,"cash_words":["$500,000"],"cta_words":["GUIDE"],
 "tension":[{"t":4.27,"type":"dropout"},{"t":19.622,"type":"filter","from":17.721},{"t":29.061,"type":"dropout"},
  {"t":42.93,"type":"riser","riser":"long","from":41.689,"boom":True,"gain":-6},{"t":54.276,"type":"filter","from":53.336},
  {"t":66.504,"type":"riser","riser":"long","from":64.743,"boom":True,"gain":-6},{"t":75.609,"type":"dropout"}],
 "blocks":[{"start":a,"end":b,"lines":[[s,[[w,t] for w,t in ws]] for s,ws in L]} for a,b,L in blocks]}
# zooms: punch at first big word of each block, slow push between
z=[];prev=0.0
for a,b,L in blocks:
    bt=[ws[0][1] for s,ws in L if s==B]
    if not bt: continue
    t=bt[0]; end=b or 79.1
    if t>prev: z.append([prev,t,1.0,1.02 if t-prev<2 else 1.04])
    sc=1.24 if t in(42.93,66.504,54.276) else 1.20 if t in(19.622,26.72,60.68,75.609) else 1.12 if t in(4.27,16.32,47.993,49.454) else 1.16
    if t==75.609: z.append([t,end,1.16,1.22])
    else: z.append([t,end,sc,sc+0.01])
    prev=end
spec["zoom"]=z
json.dump(spec,open('spec.json','w'),indent=1)
print(len(blocks),z)
