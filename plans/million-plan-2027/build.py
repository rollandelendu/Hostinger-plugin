import subprocess,sys
def ul(*x): return '<ol>'+''.join(f'<li>{i}</li>' for i in x)+'</ol>'
def st(n,t,s,num,sell,steps): return f'<section class="st"><div class="hd"><h3>{n}. {t}</h3><b>{s}</b></div><p class="num"><b>Number to hit:</b> {num}</p><p>{sell}</p>{ul(*steps)}</section>'
def todo(t,*x,note=''):
    return f'<section class="td"><h3>{t}</h3>'+(f'<p class="nt">{note}</p>' if note else '')+''.join(f'<div class="ck"><i></i><p>{i}</p></div>' for i in x)+'</section>'
def tb(h,rows,last=False,cls=''):
    return f'<table class="{cls}"><tr>'+''.join(f'<th>{c}</th>' for c in h)+'</tr>'+''.join(f'<tr class="{"tot" if last and k==len(rows)-1 else ""}">'+''.join(f'<td>{c}</td>' for c in r)+'</tr>' for k,r in enumerate(rows))+'</table>'
streams=tb(['Income stream','The math','2027 sales'],[
['1. Truckloads (Revia Tex)','30 loads x $12,900','$387,000'],
['2. AI systems for roofers (FlexFlow Labs)','38 setups x $3,500, plus 175 paid months x $500','$220,500'],
['3. Coaching','100 resellers x $577, plus 30 people x $2,000 on top of their course','$117,700'],
['4. Courses','456 bale courses x $97, plus 75 truckload and container courses x $997','$119,007'],
['5. Bale finder and social media system','App: $57,125. Social media system: $52,500','$109,625'],
['6. Personal brand','20 brand deals, 145 workshop seats, 8 paid talks','$41,065'],
['7. Goal planner app','200 people x $9 a month, about 6 months each','$10,800'],
['Total','$0 in ads','$1,005,697']],True,'m')
q=tb(['Quarter','What happens','Sales','Running total'],[
['January to March','Goal planner, coaching, bale and truckload courses, first roofers','$116,373','$116,373'],
['April to June','Bale finder, container course, social media system, affiliates, brand deals','$247,727','$364,100'],
['July to September','3 loads a month hold steady, and monthly income builds','$314,104','$678,204'],
['October to December','All 7 running, year-end course sale','$327,493','$1,005,697']],False,'q')
pace='<div class="pace">'+''.join(f'<div><b>{a}</b><span>{b}</span></div>' for a,b in [('$83,333.33','a month'),('$19,230.77','a week'),('$2,739.73','a day'),('$114.16','an hour'),('$1.90','a minute')])+'</div>'
plan=[
st(1,'Truckloads','$387,000','3 loads a month, February to November','The March shoe load counts as 1 of the 30.',['Reach out to past buyers in January, before they start looking for loads.','Post load videos on the Revia Tex page every day with the social media system.','Log every load in the tracker. A short month adds to the next one, and extra loads come off it.']),
st(2,'AI systems for roofers','$220,500','about 3 new clients a month, from 100 emails every workday','A system that answers and follows up with new leads right away. From $3,500 to set up and $500 a month. The client pays for call minutes and texts.',['Get the first 2 or 3 clients from people you know, and save their results.','Sell to roofing companies only, all year. Start in Fargo, then go city by city across the country.','Fill out their form, tell them it’s a test of how fast they reply, and time it.','Email them what happened, with a 60-second video of the system replying right away.','Follow up twice, then call them yourself.']),
st(3,'Coaching','$117,700','about 2 resellers a week, and 2 or 3 truckload and container students a month','6 months each, with one live call a week. No sales calls. Bale coaching is $577. Truckload and container coaching is $2,997 with the course included, or $2,000 more for someone who just bought the $997 course.',['Offer the matching coaching on the page right after checkout, with a sales video.','Send 5 automatic emails over 30 days to everyone who passes. Past course buyers get them too.','Film students’ wins and questions, with their permission.','Show how many of the 100 bale coaching spots are left. Close it at 100.']),
st(4,'Courses','$119,007','about 9 bale courses a week, 4 truckload courses a month, and 3 container courses a month from April','Bale course $97. $0 truckload course $997. Container export course $997, from spring. Each one is sold on its own.',['Make each video about one course only.','Give each course its own keyword. People comment it and get the link by DM.','For the $997 courses, talk about the expensive mistake: buying the wrong load.','Open the affiliate program in spring. Students earn 30% on each sale they send.','Every new buyer gets 3 automatic emails inviting them to join, on days 35, 40 and 50.']),
st(5,'Bale finder app and social media system','$109,625','about 177 app members at a time, and 1 or 2 new wholesalers a month, both from April','Bale finder: $29 or $49 a month, or $490 a year with the $97 bale course free. Social media system: $2,500 to set up, then $500 a month.',['Let coaching students test the bale finder first.','Offer it right after the bale course.','Pick a city on camera and find suppliers live. People comment their city to get the link.','Run the social media system on Revia Tex for 90 days, starting the first week of January. Write down every buyer who messages because of a post.','Show those results to wholesalers you know, with 3 sample posts made from their own videos.']),
st(6,'Personal brand','$41,065','2 or 3 brand deals a month from April, 36 seats at each of 4 workshops, and 8 paid talks in the year','Brand deals $750, workshop seats $97, paid talks $1,500.',['Post the $1 million series every week with the real numbers, good or bad.','Pitch brands you already use on camera, like AI tools and reseller apps.','Run the Claude workshop once a quarter. Sell seats by email to goal planner members and the waiting list.','Use your 2025 business summit panel to pitch chambers of commerce, small business centers and reseller events.']),
st(7,'Goal planner app','$10,800','about 17 new members a month','$9 a month, or $79 for the year paid upfront. It covers 1 full plan and 1 redo a year, and unlimited use of the dashboard. It’s the only thing you sell in the $1 million series.',['Launch it before the full plan reel goes up, by January 31 at the latest.','End each video in the series with one line: want a plan like this for yourself?','Show the real numbers from inside the app every week.','Offer it at the end of every workshop.'])]
where=tb(['Where','What you sell there'],[['The $1 million series','Goal planner only'],['Used clothing content','Courses, coaching and the bale finder'],['Email','AI systems for roofers, the social media system and workshop seats']])
T=[
'<h2>To do: this week</h2><p class="lead">These get everything moving. Do them first.</p>',
todo('First week of January','Start building the goal planner app','Post a reel about building the app, and ask people to comment PLAN to get it first','Set up PLAN in your DM bot, and save everyone who comments to a waiting list','Get the social media system posting on Revia Tex every day','Start a list of every buyer who messages Revia Tex because of a post','Read over the follow-up email to the marketing company owner, then send it','Build a list of roofing companies in Fargo, and send the first emails','Message past truckload buyers'),
'<h2 class="nb">To do: apps and systems to build</h2><p class="lead">In the order you need them.</p>',
todo('1. Goal planner app','People can enter their goal, their skills and what they know','It suggests income streams, and they keep, swap or drop each one','They pick from 3 prices for each stream, or type their own, and the total updates','If they’re short of the goal, it shows ways to close the gap','They get a plan of attack for each stream, with a number to hit','They get a dashboard to log sales. Short months carry over, and big months take some off','Limit it to 1 full plan and 1 redo a year','Set up payments: $9 a month and $79 a year','Load your own plan in as the first customer, and test it','Open it to the waiting list',note='Aim for the first week of January. January 31 at the latest.'),
todo('2. Lead reply system for roofers','Build one version you can copy for every roofer','Make a 60-second video of it replying to a lead right away',note='January, so the emails have something to show.'),
todo('3. Social media system','Get it running on Revia Tex','Set up a version you can copy for other wholesalers',note='Revia Tex in the first week of January. Ready to sell by April.'),
todo('4. Bale finder app','City search that finds suppliers, plus outreach emails','Profit calculator','Alerts when a new supplier shows up nearby (Premium)','Basic, $29 a month: 10 city searches and 50 emails','Premium, $49 a month: 40 city searches and 250 emails','Yearly, $490: Premium, with the bale course free','Have coaching students test it',note='Start after the goal planner. Launch in April.'),
todo('5. Dashboard for the marketing company owner','Build it if he says yes to the email. Let him test it for 2 weeks, then $997 to set up and $97 a month',note='Only if he says yes. This is extra money and isn’t counted in the $1,005,697.'),
'<h2>To do: get each stream ready</h2>',
todo('AI systems for roofers','Set up the email address you’ll send from, and build up to 100 emails a workday over a few weeks','Put your business address and a way to opt out in every email','Write the first email and 2 follow-ups','Ask people you know for your first 2 or 3 clients','Ask the marketing company owner if he knows any roofers'),
todo('Coaching','Pick the day and time for each live weekly call','Record the sales video for bale coaching','Record the sales video for truckload and container coaching','Add the $577 upsell page after the bale course checkout','Add the $2,000 upsell page after the $997 course checkout','Write and set up the 5 emails (days 1, 4, 10, 18 and 30). They stop when someone joins','Send the emails to past course buyers, starting with day 4','Make a simple permission form for filming students'),
todo('Courses','Put the bale course on its own page at $97','Put the $0 truckload course on its own page at $997','Pick a keyword for each course, and set each one up in the DM bot','By April: put the container course on its own page at $997','By April: open the affiliate program at 30%','By April: set up the 3 affiliate emails (days 35, 40 and 50)'),
todo('Social media system for wholesalers','By late March: write up the 90-day results from Revia Tex','List the wholesalers you know, and pick the first ones to contact','Make 3 sample posts for each one from their own videos'),
todo('Personal brand','Post the full plan reel once people can sign up for the goal planner','Pick the date for the first Claude workshop, before the end of March','Make the workshop sign-up page at $97 a seat','By April: list the brands you already use on camera, and pitch them','List chambers of commerce, small business centers and reseller events, and pitch your talk'),
'<h2 class="nb">Your weekly routine</h2><p class="lead">Once things are set up, this is what keeps the numbers moving.</p>',
todo('Every workday','Send 100 emails to roofers, and call the ones who reply','Check that Revia Tex posted'),
todo('Every week','Post one reel in the $1 million series with your real numbers','Post used clothing videos, each about one course','Host the live coaching calls','Log your sales for all 7 streams'),
todo('Every month','Log your loads, and check if you’re at 3','Compare each stream to its number to hit','Show how many bale coaching spots are left'),
todo('Every quarter','Run one Claude workshop','Look at the total, and decide what to change')]
css='''@font-face{font-family:IS;src:url(../../brand-kit/fonts/InstrumentSerif-Regular.ttf)}
@page{size:Letter;margin:.7in .75in .75in}
*{box-sizing:border-box;margin:0}body{font:11.5pt/1.45 "Liberation Sans",Arial,sans-serif;color:#1b2433}
h1,h2{font-family:IS,serif;font-weight:400;color:#1d3557;line-height:1.05}h1{font-size:46pt}
h2{font-size:29pt;break-before:page;break-after:avoid;margin-bottom:12pt}h2.nb{break-before:auto;margin-top:24pt}h2.f{break-before:auto;margin-top:22pt}
h3{font-size:13.5pt;color:#1d3557}p{margin-bottom:6pt}.lead{color:#4a5568;margin-bottom:12pt;break-after:avoid}
table{width:100%;border-collapse:collapse;margin:8pt 0 14pt}th{text-align:left;font-size:9.5pt;color:#4a5568;border-bottom:1.5pt solid #1d3557;padding:5pt 8pt 5pt 0}td{padding:7pt 8pt 7pt 0;border-bottom:.6pt solid #cfd7e2;vertical-align:top}
.m td:first-child{font-weight:700;width:36%}.m td:last-child,.m th:last-child,.q td:nth-child(n+3),.q th:nth-child(n+3){text-align:right;padding-right:0;white-space:nowrap;padding-left:10pt}.q td:first-child{white-space:nowrap}
.tot td{font-weight:700;background:#1d3557;color:#fff;border:0}.tot td:first-child{padding-left:8pt}.m .tot td:last-child{padding-right:8pt}
.pace{display:flex;justify-content:space-between;background:#1d3557;color:#fff;padding:12pt 14pt;margin:10pt 0 6pt}.pace b{display:block;font:400 20pt/1.1 IS,serif;color:#f0b03f}.pace span{font-size:10pt}
.st{break-inside:avoid;padding:12pt 0;border-top:1.5pt solid #1d3557}.hd{display:flex;justify-content:space-between;align-items:baseline;margin-bottom:5pt}.hd b{font:400 20pt/1 IS,serif;color:#1d3557}
ol{padding-left:18pt}li{margin-bottom:3pt}
.td{break-inside:avoid;margin-bottom:15pt}.td h3{margin-bottom:5pt}.nt{color:#4a5568;font-size:10.5pt}
.ck{display:flex;gap:9pt;margin-bottom:5pt}.ck i{flex:none;width:12pt;height:12pt;border:1.3pt solid #1d3557;border-radius:2pt;margin-top:1.5pt}.ck p{margin:0}
.sm{font-size:9.5pt;color:#4a5568}'''
html=f'''<!doctype html><html lang="en"><meta charset="utf-8"><title>My $1 million plan for 2027</title><style>{css}</style><body>
<h1>My $1 million plan for 2027</h1><p class="lead" style="margin-top:8pt">7 income streams, $0 in ads, <b>$1,005,697 in sales</b>.</p>
{streams}<h3>What $1 million takes</h3>{pace}<p class="sm">These are goals for sales, not profit, and not a promise of what anyone else will make.</p>
<h2>The year, quarter by quarter</h2>{q}<h2 class="f">What you sell where</h2>{where}
<h2>Plan of attack</h2>{''.join(plan)}{''.join(T)}</body></html>'''
open('plan.html','w').write(html)
