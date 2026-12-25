import json
d=json.load(open('outc/c.json'));WS=[w for s in d['segments'] for w in s['words'] if 'start' in w]
def W(t0,t1,txt=None):
    ws=[(w['word'],round(w['start'],3)) for w in WS if t0-0.005<=w['start']<=t1+0.005]
    if txt is not None:
        txt=txt.split('|'); assert len(txt)==len(ws),(t0,t1,ws,txt); ws=[(a,t) for a,(_,t) in zip(txt,ws)]
    return ws
def E(t0,t1,txt=None): return ['eyebrow',W(t0,t1,txt)]
def G(t0,t1,txt=None): return ['big',W(t0,t1,txt)]
def I(t0,t1,txt=None): return ['italic',W(t0,t1,txt)]
B=[
(0.03,2.15,[E(0.06,0.48,'this|is|a'),G(0.56,0.56,'BAD'),I(0.78,1.22,'way|to|make|money')]),
(2.19,4.72,[E(2.22,3.02,'this|is|a'),G(3.12,3.12,'GOOD'),I(3.32,3.78,'way|to|make|money')]),
(4.80,7.88,[E(4.83,5.69,'this|is|an'),G(6.05,6.05,'EXCELLENT'),I(6.47,6.93,'way|to|make|money')]),
(7.93,8.88,[E(7.95,7.95,"here's"),G(8.25,8.25,'WHY')]),
(10.58,12.32,[E(10.61,11.57,'so|the|first|one|is|a'),G(11.65,11.65,'RESELLER')]),
(12.33,14.93,[E(12.35,12.51,'they|spend'),G(12.87,12.87,'HOURS'),I(13.27,14.31,'going|through|bins|at|Goodwill.')]),
(14.95,18.90,[E(14.97,16.09,'then|they|spend|more|hours|taking'),G(16.51,16.51,'PICTURES'),I(16.99,18.57,'of|every|item|they|want|to|list.')]),
(18.93,24.80,[E(18.95,20.20,'then|they|spend|even|more|hours'),G(20.80,20.80,'UPLOADING'),I(23.12,24.12,'and|optimizing|for|keywords.')]),
(24.83,26.33,[E(24.86,25.36,'all|for|a'),G(25.40,25.40,'$25'),['italic',[['profit.',25.85]]]]),
(26.36,27.55,[['eyebrow',[['we',26.36],['rate',26.62],['this',26.96]]],G(27.16,27.16,'BAD')]),
(27.56,30.55,[E(27.58,28.68,'because|it|requires|so|much'),G(28.92,28.92,'WORK'),I(29.30,30.14,'for|so|little|profit.')]),
(30.58,33.33,[E(30.62,32.10,'the|second|is|what|I|call|a'),G(32.32,32.78,'MINI|WHOLESALER')]),
(33.36,38.62,[E(33.38,35.63,'they|buy|bales|from|wholesalers|and|just|sell|them'),G(36.01,36.33,'AS|IS'),I(37.97,38.23,'at|a|markup.')]),
(38.66,40.95,[E(38.69,39.65,'they|skip|the|hours|at'),G(39.79,40.23,'GOODWILL|BINS')]),
(40.98,46.40,[E(41.04,43.40,'hours|uploading|and|listing|and|still|make'),G(43.62,43.84,'MORE|MONEY'),I(44.09,44.38,'than|the|resellers')]),
(46.42,47.85,[E(46.45,47.05,'so|we|rate|this'),G(47.37,47.37,'GOOD')]),
(47.88,52.42,[E(47.91,50.11,'because|the|effort|and|time|requirement|is'),G(50.33,50.33,'LOWER'),I(50.83,51.97,'but|the|profit|is|great.')]),
(52.45,59.10,[E(52.47,53.71,'the|only|downside|is|that|your'),G(53.89,54.31,'PHYSICAL|PRESENCE'),I(54.72,54.84,'is|required')]),
(59.12,64.80,[E(59.14,60.54,'and|also|you|need|a'),G(60.88,61.40,'PHYSICAL|LOCATION')]),
(64.82,66.62,[E(64.84,65.77,'the|third|is|a'),G(65.91,65.91,'WHOLESALER')]),
(66.64,69.42,[E(66.67,67.43,'they|buy|and|sell'),G(67.83,67.83,'TRUCKLOADS'),I(68.57,68.97,'of|used|clothing')]),
(69.45,71.87,[E(69.47,69.71,'just|sending'),G(70.23,70.23,'EMAILS'),I(70.67,71.51,'and|making|phone|calls.')]),
(71.89,73.30,[E(71.91,72.37,'we|rate|this'),G(72.83,72.83,'EXCELLENT')]),
(73.31,75.18,[E(73.33,74.15,'because|they|can|do|it|from'),G(74.58,74.58,'ANYWHERE')]),
(75.20,77.55,[E(75.22,75.74,'a|library|today,'),I(76.24,76.84,'a|hot|tub|tomorrow.')]),
(77.57,82.18,[E(77.59,79.91,"doesn't|matter|because|their|physical|presence|is"),G(80.15,80.39,'NOT|REQUIRED'),I(81.27,81.75,'to|make|a|sale.')]),
(82.19,88.10,[E(82.21,83.89,'and|the|best|part|is|that|they|do|it|all'),G(84.23,84.66,'RISK|FREE'),I(86.36,87.68,'before|they|even|buy|it.')]),
(88.12,90.88,[E(88.14,89.02,'I|personally|sold|over'),G(89.38,89.86,'9M|_|LBS')]),
(90.89,95.40,[E(90.90,91.00,'and|generated'),G(91.54,91.54,'$500K'),I(92.48,92.98,'in|a|single|year')]),
(95.42,101.99,[E(95.48,96.67,'and|I|just|recorded|a'),G(97.63,97.63,'TUTORIAL'),I(100.71,101.65,'step|by|step.')]),
(102.0,None,[E(102.01,103.75,'so|if|you|want|access,|just|comment|the|word'),G(104.07,104.07,'ACCESS')]),
]
blocks=[]
for s,e,ls in B:
    L=[]
    for st,ws in ls:
        ws=[x for x in ws if x[0]!='_']; L.append([st,ws])
    blocks.append(dict(start=s,end=e,lines=L))
Z=[[0,7.9,1.0,1.04],[10.58,11.65,1.0,1.02],[11.65,12.33,1.08,1.09],[25.40,26.36,1.10,1.12],[27.16,27.56,1.10,1.11],
[28.92,30.55,1.06,1.08],[36.01,38.6,1.05,1.07],[43.62,46.4,1.06,1.08],[47.37,47.88,1.10,1.11],[50.33,52.42,1.04,1.07],
[53.89,59.1,1.03,1.06],[72.83,73.3,1.10,1.11],[74.58,75.18,1.08,1.09],[80.15,82.18,1.05,1.07],[84.23,88.1,1.06,1.10],
[89.38,90.88,1.12,1.13],[91.54,95.4,1.08,1.10],[95.42,102.0,1.0,1.04],[102.0,104.07,1.04,1.07],[104.07,106,1.12,1.15]]
spec=dict(block_center_y=1450,caption_y=1420,font_scale=0.86,zoom_anchor=[540,950],word_fixes={"axis":"ACCESS","bills":"bales","vince":"bins"},
 cash_words=['$25','$500K'],blocks=blocks,zoom=Z)
json.dump(spec,open('spec.json','w'),indent=0)
print(len(blocks))
