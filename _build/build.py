#!/usr/bin/env python3
"""Generates the TOMfit.app static pages into the repo folder."""
import html, json, os
OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://tomfit.app'
import hashlib
V = lambda f: hashlib.md5(open(os.path.join(OUT, f), 'rb').read()).hexdigest()[:8]
E = html.escape
import datetime, re as _re
TODAY = datetime.date.today().isoformat()
# Shop policies for Google (all shop items are instant digital downloads)
POL_COUNTRIES = ["GB", "US", "IE", "FR", "DE", "PL", "NL", "ES", "IT"]
RETURNS = {"@type": "MerchantReturnPolicy", "applicableCountry": POL_COUNTRIES, "returnPolicyCategory": "https://schema.org/MerchantReturnNotPermitted", "url": SITE + "/legal#terms"}
SHIPPING = {"@type": "OfferShippingDetails", "shippingRate": {"@type": "MonetaryAmount", "value": 0, "currency": "GBP"},
            "shippingDestination": [{"@type": "DefinedRegion", "addressCountry": c} for c in POL_COUNTRIES],
            "deliveryTime": {"@type": "ShippingDeliveryTime", "handlingTime": {"@type": "QuantitativeValue", "minValue": 0, "maxValue": 0, "unitCode": "DAY"}, "transitTime": {"@type": "QuantitativeValue", "minValue": 0, "maxValue": 0, "unitCode": "DAY"}}}
ORG = {"@type": "Organization", "@id": SITE + "/#org", "name": "TOMfit.app", "alternateName": "TOMfit", "url": SITE + "/", "logo": SITE + "/img/logo-tomfit-app.png", "email": "hello@tomfit.app", "sameAs": ["https://tomtech.news"], "hasMerchantReturnPolicy": RETURNS}
def LD(*nodes):
    return '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": list(nodes)}, ensure_ascii=False) + '</script>\n'
def CRUMB(*pairs):
    items = [("Home", "/")] + list(pairs)
    return {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + u} for i, (n, u) in enumerate(items)]}
def PAGE(path, name, desc, typ="WebPage", **kw):
    d = {"@type": typ, "@id": SITE + path, "url": SITE + path, "name": name, "description": desc, "inLanguage": "en-GB", "isPartOf": {"@id": SITE + "/#site"}, "publisher": {"@id": SITE + "/#org"}}
    d.update(kw); return d
FREE = {"@type": "Offer", "price": "0", "priceCurrency": "GBP"}

MAILTO = 'mailto:hello@tomfit.app?subject=I%20would%20like%20to%20be%20a%20TOMfit%20tester'
CURRENCY = 'Payment is taken in pounds (£). Dollar prices are a guide only – your bank converts the amount, so the final charge may be slightly different (often a little lower).'

def head(path, title, desc, extra=''):
    url = SITE + path
    return f'''<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="TOMfit.app">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/img/og-image.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0a45a3">
<link rel="icon" href="/favicon.png" type="image/png">
<link rel="apple-touch-icon" href="/img/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&amp;display=swap">
<link rel="stylesheet" href="/assets/site.css?v={V('assets/site.css')}">
{extra}</head>
<body>
<a class="skip" href="#main">Skip to content</a>
'''

def header(page, pill):
    nav = [('home', 'Home', '', '/'), ('test', 'Test TOM', 'fit', '/test-tomfit'), ('app', 'The App', '', '/the-app'),
           ('info', 'Info-Bank', '', '/info-bank'), ('tools', 'Tools', '', '/tools'), ('shop', 'Shop', '', '/shop'), ('puzzles', 'Puzzles', '', '/puzzles')]
    navh = ''.join(f'<a href="{h}" class="navl{" on" if k == page else ""}"{" aria-current=\"page\"" if k == page else ""}>{a}{f"<span class=\"py\">{b}</span>" if b else ""}</a>' for k, a, b, h in nav)
    pills = [('app', 'TOM', 'fit', ' app', '/'), ('info', 'Info-Bank', '', '', '/info-bank'), ('tools', 'Tools', '', '', '/tools'),
             ('shop', 'Shop', '', '', '/shop'), ('puzzles', 'Puzzles', '', '', '/puzzles')]
    pillh = ''.join(f'<a href="{h}" class="pill{" on" if k == pill else ""}"{" target=\"_blank\" rel=\"noopener\"" if k == "tomtech" else ""}>{a}{f"<span class=\"py\">{b}</span>" if b else ""}{c}</a>' for k, a, b, c, h in pills)
    imgs = ''.join(f'<img src="/img/{m}.jpg" alt="" width="520" height="1127">' for m in ['08_exercise_kettlebell_swing', '09_settings', '01_walk', '03_health', '05_meds'])
    dots = '<span></span>' * 9
    slim = page != 'home'
    return f'''<header class="hd{' slim' if slim else ''}">
<div class="wrap">
  <div class="topbar">
    <a href="/" class="logo" aria-label="TOMfit.app home"><img src="/img/logo-tomfit-app-header.svg" alt="TOMfit.app" width="1778" height="474"></a>
    <nav class="navs" aria-label="Main menu">{navh}</nav>
  </div>
  {'' if slim else hero(page, imgs, dots)}
</div>
</header>
{'<a class="tbanner" href="/test-tomfit">Test TOMfit app &amp; get 1 year free of charge.</a>' if (page == 'home' or pill in ('info', 'tools', 'shop', 'puzzles')) else ''}
'''

def hero(page, imgs, dots):
    tag = 'h1' if page == 'home' else 'div'
    return f'''<div class="hero">
    <div>
      <{tag} class="hh">Getting<br>health back<br><span>under control</span></{tag}>
      <p>I created TOMfit for people like me: 50+, struggling with weight, living with diabetes and unsure where to begin. No judgement, no impossible routines – just simple ways to start and keep going.</p>
    </div>
    <div class="carw">
      <div class="car" data-car>
        <button class="rbtn" data-prev aria-label="Previous picture">‹</button>
        <div class="imgs">{imgs}</div>
        <button class="rbtn" data-next aria-label="Next picture">›</button>
      </div>
      <div class="cap" data-cap aria-live="polite"></div>
      <div class="dots" data-dots aria-hidden="true">{dots}</div>
    </div>
  </div>'''

FOOTER = '''<footer class="ft">
<div class="wrap">
  <p class="slog">You do not have to become an athlete.<br>You only have to begin.</p>
  <div class="fcols">
    <div><b>Contact</b><a href="mailto:hello@tomfit.app" style="font-size:18px;font-weight:600">hello@tomfit.app</a></div>
    <div><b>Legal</b><div class="flinks"><a href="/legal#privacy">Privacy policy</a><a href="/legal#terms">Terms of sale</a><a href="/legal#health">Health notice &amp; disclaimer</a><a href="/test-tomfit">Tester terms</a></div></div>
  </div>
  <div class="fbar"><span>© 2026 TOMfit · tomfit.app</span></div>
  <p class="fdisc">Disclaimer: all information on this website is general information only. It is not medical advice and is not designed to replace advice from your doctor or another qualified healthcare professional. TOMfit is not a medical device.</p>
</div>
</footer>
<script src="/assets/site.js?v=__JSV__" defer></script>
</body>
</html>
'''

FOOTER = FOOTER.replace('__JSV__', V('assets/site.js'))

def page(fn, path, title, desc, nav, pill, body, extra=''):
    with open(os.path.join(OUT, fn), 'w') as f:
        f.write(head(path, title, desc, extra) + header(nav, pill) + body + FOOTER)

# ------------------------------------------------------------------ HOME
FEATS = [('Walk', '01_walk', 'Time, distance, steps and speed, with simple daily goals.', 'walk'),
         ('Health', '03_health', 'Blood glucose, blood pressure, weight and fasting – plus a report.', 'health'),
         ('Meds &amp; supps', '05_meds', 'Your list, daily times and a tick when you have taken them.', 'meds'),
         ('Exercises', '07_exercise_daily_core_chair_squats', '10 easy exercises with large pictures, at your own pace.', 'exercises'),
         ('Settings', '09_settings', 'Switch parts on or off, set your goals. Data stays on your phone.', 'settings')]
steps = [('1', '', 'Register', 'Scan the QR code or email hello@tomfit.app. All we ask for is your first name, age and the Gmail address on your Android phone.'),
         ('2', '', 'Receive the app', 'We send you a link to install TOMfit from Google Play. The app is free of charge.'),
         ('3', '', 'Use the app', 'Use it as you like, as much as you want, for 2 weeks – and keep it on your phone for 3 weeks, while Google finishes its checks.'),
         ('4', '', 'Tell us what you think', 'After week 1 and week 2 we email you 3 short questions: what would you like to change, remove or introduce? Just reply.'),
         ('5', '', 'End of test', 'We consider all your feedback, make changes to the app and submit it to Google Play. We will let you know what we changed.'),
         ('6', ' y', 'Your reward', 'On the Official Launch Day you receive <b>1 full year of TOMfit free of charge</b>, as our thank you.')]
HOME_T = 'TOMfit.app – Simple Health App, Free Health Tools & Puzzles for 50+'
HOME_D = 'Walk more, track blood pressure, blood sugar and weight, and never miss your meds with the TOMfit app for over-50s. Plus a free BMI calculator, plain-English health guides and brain puzzles.'
HOME_LD = LD(ORG, {"@type": "WebSite", "@id": SITE + "/#site", "name": "TOMfit.app", "alternateName": "TOMfit", "url": SITE + "/", "description": "Health and fitness for adults over 50: a simple health app, free health tools, free health guides and free puzzles.", "inLanguage": "en-GB", "publisher": {"@id": SITE + "/#org"}},
    PAGE("/", HOME_T, HOME_D))

# ------------------------------------------------------------------ APP
S = [
 ('walk', 'walk', 'Walk', 'TOMfit promotes brisk walking – a moderate-intensity form of walking: 100 steps a minute or more, around 4–5 km/h (2.5–3 mph). Tap start walking and TOMfit does the rest.',
  ['Start your walk with one tap – pause or stop any time', 'Walking time, brisk minutes, distance, steps and speed', 'Simple daily goals: 30 min, 2 km, 3,000 steps – change them in Settings', 'Warm-up and walk: simple sitting and standing warm-ups before your walk', 'Progress for today, this week and the last 12 weeks'],
  ['01_walk', '11_walk_50plus', '02_walk_progress_charts'], 'people-walk', 'Brisk walking is a moderate-intensity form of walking. The WHO recommends 150–300 minutes a week. Keep an eye on your pace: 100 or more steps a minute, around 4–5 km/h (2.5–3 mph). TOMfit starts you at the easier end.'),
 ('health', 'health', 'Health', 'Keep your important numbers in one place and see at a glance whether you are going in the right direction.',
  ['Record your blood glucose', 'Record your blood pressure and pulse', 'Record your weight – BMI is worked out for you', 'Log your fasting time between last and first meal – with a plain-English guide to intermittent fasting', 'A health report to show your doctor', 'Each panel opens with one tap – only what you need, nothing more'],
  ['03_health', '10_fasting', '04_health_report'], 'people-health', 'I check my blood glucose and blood pressure at least once a day, I keep an eye on my weight and BMI, and I like to check the time between my last and first meal – all to be sure I am going in the right direction.'),
 ('meds', 'meds & supps', 'Medication & supplements', 'Your full list in one place, with the times you take them and a simple tick when it’s done.',
  ['Add a medication or supplement: name, dose and form', 'Up to 5 daily times, e.g. breakfast, lunch, bed time', 'Today’s checklist – tap “mark taken”', 'Choose days for items you don’t take every day', 'A printable list for your doctor or pharmacist'],
  ['05_meds', '06_meds_list'], 'people-meds-supps', 'It is not easy to remember all your medications and supplements. Your doctor or pharmacist asks “What do you take?” – and your mind goes blank. I know, because I had that problem too – but not any more. Register all your medications and supplements in the TOMfit app and have the full list in your pocket, ready when you need it.'),
 ('exercises', 'exercises', 'Exercises', 'Walking is a great start, but muscles need a little more. TOMfit has 10 easy exercises with large, clear pictures.',
  ['Daily core: chair squats, calf raises, wall push-ups and more', 'Kettlebell exercises twice a week', 'Count your reps against your own starting point', 'A safety page before you begin', 'Go at your own pace – no levels, no pressure'],
  ['07_exercise_daily_core_chair_squats', '08_exercise_kettlebell_swing'], 'people-exercises', 'The TOMfit app invites you to choose at least 3 very basic daily core exercises – 10 minutes at most – and at least 3 kettlebell exercises, 2–3 times a week. Read the safety notes and tips before you start. Charts show your progress.'),
 ('settings', 'settings', 'Settings', 'Make TOMfit yours. Keep only the parts you need and set goals that suit you.',
  ['Switch off any part you don’t need – walking, health logs, fasting, meds or exercises – and switch it back on any time', 'Set your own walking goals and change them as you progress', 'Units set automatically – metric or imperial', 'Choose your kettlebell weight', 'All your data stays on your phone – back it up any time'],
  ['09_settings'], 'people-settings', 'The TOMfit app is very flexible – it is designed to work for you and with you. Adjust your baseline goals, switch off any part of the app you don’t use, set your kettlebell weight, and more.'),
]
# Important information under each app part (texts moved from the app in TOMfit 50)
IMP = {
 'walk': ([('short term benefits', '', [
     ('Heart and circulation', 'brisk walking raises your heart rate into the moderate aerobic zone. This strengthens the heart and improves blood flow around the body.'),
     ('Blood sugar', 'working leg and core muscles take glucose out of the blood to use as fuel. A walk after a meal helps flatten the post-meal spike.'),
     ('Mood and focus', 'walking releases endorphins. They ease stress and help you think more clearly, often within minutes.'),
     ('Easy on joints', 'brisk walking burns more calories than strolling, without the hard impact that running puts on knees and hips.')]),
   ('8 – 12 weeks benefits', ' b', [
     ('Lower blood pressure', 'regular walking keeps blood vessels flexible. This helps lower both numbers of a reading: systolic (top) and diastolic (bottom).'),
     ('Body composition', 'helps reduce visceral fat and waist size, while keeping your leg muscles strong.'),
     ('Stamina', 'your muscles build more mitochondria (the cells’ energy makers), so stairs, hills and everyday tasks feel easier.'),
     ('Bones and metabolism', 'when you walk, your legs carry your body weight, which helps keep leg bones strong. Over time it also improves insulin sensitivity (how well your body handles sugar).')])],
  '<b>Brisk walk</b> = 100 steps a minute or more, about 2.5–3 mph (4–5 km/h). <b>The WHO recommends:</b> 150 – 300 minutes a week or more. TOMfit starts you at the easy end.'),
 'health': ([('intermittent fasting', '', [
     ('16:8 method', '16 hours of fasting and an 8-hour eating window. A simple way to support metabolic health and manage weight after 50.'),
     ('A longer break from digestion', 'generally helps improve insulin sensitivity and reduce evening snacking.'),
     ('Protein', 'after 50, most people need about 1.0–1.2 g of protein per kg of body weight, spread over the whole day, to protect muscle mass. A narrower eating window means planning your meals with intention.'),
     ('A gentler start', 'if 16:8 feels uncomfortable, try a 14:10 window.')]),
   ('fasting – caution', ' o', [
     ('Not for everyone', 'fasting is optional in TOMfit. Some people should not fast, for example if their medicines must be taken with food, or if they have a history of an eating disorder.'),
     ('Speak first', 'speak with a doctor or pharmacist before you change when you eat, especially if you have diabetes or high blood pressure.'),
     ('Listen to your body', 'stop fasting and eat if you feel shaky, sweaty, dizzy, confused or unusually tired.')])],
  'FASTLINK'),
 'exercises': ([('short term benefits', '', [
     ('Mood and energy', 'exercise releases endorphins and gets blood circulating, easing stress, brain fog and the afternoon dip.'),
     ('Blood sugar', 'working muscles take glucose from the blood more efficiently, which helps prevent spikes after meals.'),
     ('Sleep', 'physical effort helps set your body clock, so you fall asleep more easily and sleep more deeply.'),
     ('Joints', 'regular movement keeps joints lubricated and flexible, countering stiffness from long periods of sitting.')]),
   ('8 – 12 weeks benefits', ' b', [
     ('Heart and lungs', 'regular sessions lower your resting heart rate and blood pressure, so everyday tasks take less effort.'),
     ('Muscle and bone', 'lifting weights and resistance training protects against muscle loss after 50 (sarcopenia) and helps keep bones strong.'),
     ('Body composition', 'more lean muscle and less visceral fat help your body burn more calories, even at rest.'),
     ('Brain and immunity', 'regular exercise supports memory and focus, and helps improve immune resilience.')])],
  '<b>Start easy:</b> every exercise in the app starts at 1 set. <b>3 × 10</b> is our recommendation – you can reach it in stages. Kettlebells: begin with 4–6 kg (women) or 6–10 kg (men), twice a week with a rest day in between. Finish each set feeling you could do 2–3 more – effort, never pain.'),
}
def _imp(i):
    if i not in IMP: return ''
    cols, box = IMP[i]
    if box == 'FASTLINK':
        box = '<b>Want to know more?</b> Read our free guide <a href="/info-bank">Intermittent fasting in the Info-Bank</a>.'
    c = ''.join(f'<div><span class="ilab{k}">{E(l)}</span><ul>' + ''.join(f'<li class="{k.strip()}"><b>{E(t)}</b> – {E(x)}</li>' for t, x in pts) + '</ul></div>' for l, k, pts in cols)
    return f'<div class="imp"><div class="imph"><h3>Important information</h3></div><div class="icols">{c}</div><p class="ibox">{box}</p></div>'
def _tab(i, l, cls=''):
    return f'<button class="gbtn{cls}" role="tab" data-tab aria-controls="{i}" aria-selected="false">{E(l)}</button>'
tabs = ''.join(_tab(i, l) for (i, l, *_r) in S) + _tab('qa', 'Q & A', ' og')

WEL = [('Walk, Health, Meds &amp; Supps, Exercises, Settings', 'The five parts of the TOMfit app, with pictures, on The App page.', '/the-app#walk', ''),
       ('Q &amp; A', 'Quick answers to “How” and “Where” questions about using the app.', '/the-app#qa', ' o'),
       ('Info-Bank', 'Free plain-English guides to read and download as PDF.', '/info-bank', ''),
       ('Tools', 'A free BMI calculator, a health-numbers checker and a unit converter.', '/tools', ''),
       ('Shop', 'Printable step-by-step guides with instant download.', '/shop', ''),
       ('Puzzles', 'Free memory and concentration exercises for your brain. Games and puzzles keep you sharp and engaged.', '/puzzles', ''),
       ('Test TOMfit', 'Test the app for 2 weeks and earn 1 year free.', '/test-tomfit', ' y')]
welcome = f'''<section class="sec wide" id="welcome" data-name="Welcome">
    <div class="col">
      <h2>Welcome to TOM<span style="color:#d99a00">fit</span> app</h2>
      <p><b>Your first complete step to getting your health back under control.</b> TOMfit is made for people aged 50+. It brings everything you need into one simple app, in five parts:</p>
      <ol class="wparts">
        <li><b>Brisk walking:</b> brisk walking counts as moderate-intensity exercise. TOMfit tracks your walks and shows your progress in clear charts, with simple advice along the way.</li>
        <li><b>Health logs:</b> keep your blood glucose, blood pressure, weight and BMI, and fasting times all in one place.</li>
        <li><b>Medications and supplements:</b> one list of everything you take, with reminders and a health report you can show your doctor.</li>
        <li><b>Exercises:</b> simple daily exercises and kettlebell workouts to build strength and stamina.</li>
        <li><b>Settings:</b> make the app truly yours. Switch off any part you don't need, and mix and match the rest.</li>
      </ol>
      <p><b>Your privacy comes first.</b> There's no registration, no login and no password. The app doesn't collect your data. Everything you enter stays on your phone, and you're always in control.</p>
      <p>This website is your guide to the app and more. Here is what you will find:</p>
      <div class="wcards">{"".join(f'<a class="wcard{c}" href="{h}"><b>{t}</b><span>{d}</span></a>' for t, d, h, c in WEL)}</div>
      <p class="small">TOMfit is not a medical device. Our website and app are not designed to give medical advice, and it is NOT our intention to do so. If you have concerns about your health, please speak to your doctor.</p>
    </div>
  </section>
  '''
QA = [('Getting started', [
        ('How do I install TOMfit?', 'TOMfit is being tested now. Register as a tester (see Test TOMfit on the Home page) and we send you a link to install it from Google Play.'),
        ('Where is my information stored?', 'Only on your phone. Nothing is sent anywhere.'),
        ('Can I use TOMfit without an account?', 'Yes. There is no sign-up or login.'),
        ('How do I switch off a part I don’t use?', 'Settings &gt; page 1 – your app. Switch off walking, health, meds &amp; supps or exercises.'),
        ('Can I use TOMfit on an iPhone?', 'TOMfit is made for Android phones.')]),
      ('Walk', [
        ('How do I start a walk?', 'On the Walk page, tap start walking. Tap pause / stop to pause or finish.'),
        ('How do I change my walking goals?', 'Settings &gt; page 2 – your goals &gt; adjust your walking goals.'),
        ('Can I walk with the screen off?', 'Yes. TOMfit keeps counting your steps.'),
        ('How do I make distance and speed more exact?', 'Settings &gt; page 2 – your goals &gt; your step length.'),
        ('Where do I see my walking progress?', 'Walk page &gt; progress: today, this week and the last 12 weeks.')]),
      ('Health', [
        ('How do I record my blood pressure?', 'Health page &gt; blood pressure &gt; add new entry.'),
        ('Where do I see my earlier results?', 'Health page &gt; recent logs.'),
        ('Can I record blood sugar in mg/dL?', 'Yes. Settings &gt; page 1 – your app &gt; blood glucose unit.'),
        ('How do I log my fasting time?', 'Health page &gt; fasting time &gt; add new entry, then choose the day on the calendar.'),
        ('How do I show my results to my doctor?', 'Use the health report on the Health page.')]),
      ('Meds &amp; Supps and Exercises', [
        ('How do I add a medication or supplement to my list?', 'Meds &amp; Supps page &gt; add new entry. Type the name and choose the time.'),
        ('How do I get a reminder?', 'Choose a time for your item. TOMfit shows a reminder when it is due.'),
        ('Can I switch the reminders off?', 'Yes. Tap “reminder off” on the reminder, or switch them off in Settings.'),
        ('How do I choose my kettlebell weight?', 'Settings &gt; page 2 – your goals &gt; adjust your weight.'),
        ('Where do I find the exercise safety notes?', 'On the Exercises page, before you start.')]),
      ('Settings and your data', [
        ('How do I change between km and miles?', 'Settings &gt; page 1 – your app &gt; units.'),
        ('How do I make the text bigger?', 'Settings &gt; page 3 – your data &gt; text size.'),
        ('How do I back up my data?', 'Settings &gt; page 3 – your data &gt; backup &amp; restore.'),
        ('How do I delete all my data?', 'Settings &gt; page 3 – your data &gt; delete my data.'),
        ('Can I move my data to a new phone?', 'Yes, through Google Drive – not directly from phone to phone. On the old phone, save a backup (Settings &gt; page 3 – your data &gt; backup &amp; restore) and keep it on your Google Drive. On the new phone, install TOMfit, then restore the backup from your Google Drive.')])]
qa = f'''<section class="sec wide" id="qa" role="tabpanel" data-name="Q &amp; A" hidden>
    <div class="col">
      <h2>Questions &amp; answers</h2>
      {"".join(f'<div class="qg"><h3>{g}</h3>' + "".join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q, a in items) + '</div>' for g, items in QA)}
      <p class="qnote">If you can’t find the answer to your question, please contact our team: <a href="mailto:hello@tomfit.app">hello@tomfit.app</a></p>
    </div>
  </section>
  '''
secs = ''
for x, (i, l, t, intro, pts, imgs, ph, q) in enumerate(S):
    one = len(imgs) == 1
    secs += f'''<section class="sec" id="{i}" role="tabpanel" data-name="{E(t)}" data-imgs="{"|".join("/img/" + m + ".jpg" for m in imgs)}"{"" if x == 0 else " hidden"}>
    <div class="col">
      <h2>{E(t)}</h2>
      <p>{E(intro)}</p>
      <ul>{"".join(f"<li>{E(p)}</li>" for p in pts)}</ul>
    </div>
    <div class="shot">
      <div class="row">
        <button class="sbtn" data-d="-1" aria-label="Previous picture"{" disabled" if one else ""}>‹</button>
        <img src="/img/{imgs[0]}.jpg" alt="{E(t)} page of the TOMfit app" width="520" height="1127"{" loading=\"lazy\"" if x else ""}>
        <button class="sbtn" data-d="1" aria-label="Next picture"{" disabled" if one else ""}>›</button>
      </div>
      <span class="small" style="font-size:15px" data-no>Picture 1 of {len(imgs)}</span>
    </div>
    <div class="col">
      <img class="photo" src="/img/{ph}.jpg" alt="" width="1200" height="900" loading="lazy">
      <p class="pq">{E(q)}</p>
    </div>
    {_imp(i)}
  </section>
  '''
app = f'''<main id="main" class="pg" style="padding-top:40px;gap:34px">
  <div class="gp" role="tablist" aria-label="Parts of the app">{tabs}</div>
  {secs}{qa}
  <div class="appnav">
    <button class="btn o" data-prevtab>← Q &amp; A</button>
    <a class="btn y" href="/test-tomfit">Become a tester – earn 1 year free</a>
    <button class="btn o" data-nexttab>Health →</button>
  </div>
</main>
'''
APP_T = 'Health App for Over-50s – Walking, Blood Pressure & Meds | TOMfit.app'
APP_D = 'TOMfit is a simple, private Android health app for over-50s: brisk-walk tracker, blood pressure, blood sugar and weight log, meds and supplements list and easy exercises. Guide, questions and answers.'
HOMEQUOTE = '''<main class="pg home" style="padding-top:0">
<section>
  <figure class="quote" style="margin:0 auto">
    <div class="eyebrow">Built from experience and the need to change</div>
    <blockquote>My back to health companion</blockquote>
    <p>After years of desk work and almost no exercise, I had a serious problem with my weight, type 2 diabetes, high blood pressure, sleep apnoea and more. My health was in dire straits, and I could not ignore it any longer. TOMfit begins where many people over 50 actually are. Let’s make the change together.</p>
    <figcaption class="who"><span>T</span><div><b>Tom</b> <span style="font-size:15px;opacity:.85">· Founder of TOMfit</span></div></figcaption>
  </figure>
</section>
</main>
'''
APPLD = {"@type": "MobileApplication", "@id": SITE + "/#app", "name": "TOMfit", "operatingSystem": "Android", "applicationCategory": "HealthApplication",
         "description": APP_D, "url": SITE + "/", "image": SITE + "/img/01_walk.jpg", "publisher": {"@id": SITE + "/#org"},
         "audience": {"@type": "PeopleAudience", "suggestedMinAge": 50},
         "featureList": ["Brisk walking tracker: time, distance, steps and speed", "Blood pressure log", "Blood sugar (glucose) log", "Weight and fasting log", "Health report for your doctor", "Meds and supplements list with reminders", "10 easy exercises with large pictures", "Data stays on your phone"]}
homemain = f'''<main id="main" class="pg" style="padding-top:40px;gap:34px">
  {welcome}
</main>
'''
page('index.html', '/', HOME_T, HOME_D, 'home', 'none', homemain + HOMEQUOTE, HOME_LD + LD(APPLD))
page('the-app.html', '/the-app', APP_T, APP_D, 'app', 'none', app, LD(PAGE("/the-app", APP_T, APP_D), CRUMB(("The App", "/the-app")), APPLD))

testpage = f'''<main id="main" class="pg home">
<section id="testers" class="testers" aria-labelledby="th">
  <div class="tcols">
    <div>
      <span class="tag">We are looking for testers</span>
      <h2 id="th" class="bigh">Test TOM<span class="fit">fit</span> for 2 weeks.<br><span class="b">Earn 1 year free.</span></h2>
      <p style="font-size:20px;line-height:1.55">We need your help to test and improve our app. Use the app free of charge for 2 weeks, tell us what you think, and receive <b>a full year's subscription to TOMfit, free of charge</b>, as a thank you for your valuable contribution.</p>
      <div class="steps">{"".join(f'<div class="step"><span class="{c.strip()}">{n}</span><div><b>{t}</b><div>{d}</div></div></div>' for n, c, t, d in steps)}</div>
      <p class="why"><b>We value your feedback.</b> Your contribution will help us improve the TOMfit app. Testing takes 2 weeks. As our thank you, you become a <b>Founding Friend of TOMfit</b> and receive a full year's subscription to TOMfit, free of charge.</p>
      <p style="font-size:15px;color:#33496b;line-height:1.5;margin-top:10px">Your details: we keep only your first name, age and email address, and use them only for the test. To give you the test version, we add your Gmail address to TOMfit's private tester list on Google Play, which Google handles under its own privacy policy. We delete your details on request, or 30 days after the test ends. <a href="/legal#privacy">Privacy &amp; tester terms</a></p>
    </div>
    <div class="qrbox">
      <img src="/img/tester-qr.png" alt="QR code: scan to email us and register as a TOMfit tester" width="240" height="240">
      <div style="font-size:17px;line-height:1.45">Scan with your phone camera,<br>or tap the button:</div>
      <a class="btn y" href="{MAILTO}">Register as a tester</a>
      <div style="font-size:15px;color:#33496b;line-height:1.45">You need an Android phone and a Google (Gmail) account.<br>Places are limited.</div>
    </div>
  </div>
</section>
</main>
'''
TT_T = 'Test the TOMfit App for 2 Weeks – Earn 1 Year Free | TOMfit.app'
TT_D = 'Test the TOMfit health app for 2 weeks and earn a full year free from Launch Day. For adults over 50 with an Android phone. Register by email.'
page('test-tomfit.html', '/test-tomfit', TT_T, TT_D, 'test', 'none', testpage, LD(PAGE("/test-tomfit", TT_T, TT_D), CRUMB(("Test TOMfit", "/test-tomfit"))))

# ------------------------------------------------------------------ INFO-BANK (panels + archives; articles live in assets/articles.js)
def src_main(n):
    return open(os.path.join(OUT, '_build', 'source', n + '.main.html'), encoding='utf-8').read()
ARTS = [dict(_re.findall(r'(\w+): "([^"]*)"', '{ id:' + m)) for m in _re.findall(r'\{ id:([^}]*)\}', open(os.path.join(OUT, 'assets', 'articles.js'), encoding='utf-8').read())]
def ARTLIST(name):
    return {"@type": "ItemList", "name": name, "numberOfItems": len(ARTS), "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "item": {"@type": "Article", "headline": a["full"], "url": SITE + a["pdf"], "encodingFormat": "application/pdf", "datePublished": a["added"], "isAccessibleForFree": True, "inLanguage": "en-GB", "author": {"@id": SITE + "/#org"}, "publisher": {"@id": SITE + "/#org"}}} for i, a in enumerate(ARTS)]}
ARTNOS = '<noscript><ul>' + ''.join(f'<li><a href="{a["pdf"]}">{E(a["full"])}</a> – free PDF</li>' for a in ARTS) + '</ul></noscript>\n'
IBCSS = f'<link rel="stylesheet" href="/assets/info-bank.css?v={V("assets/info-bank.css")}">\n'
IBJS = f'<script src="/assets/articles.js?v={V("assets/articles.js")}" defer></script>\n<script src="/assets/info-bank.js?v={V("assets/info-bank.js")}" defer></script>\n'
IB_T = 'Free Health Guides for Over-50s – Vitamin B12, D3, Creatine & More | TOMfit.app'
IB_D = 'Free plain-English health guides for adults 50+: sarcopenia (muscle loss), intermittent fasting, brisk walking, kettlebells, creatine, magnesium glycinate, vitamin B12 and vitamin D3 & K2. Free PDF downloads.'
page('info-bank.html', '/info-bank', IB_T, IB_D,
     'info', 'info', src_main('info-bank') + ARTNOS + IBJS, IBCSS + LD(PAGE("/info-bank", IB_T, IB_D, "CollectionPage", mainEntity=ARTLIST("TOMfit Info-Bank health guides")), CRUMB(("Info-Bank", "/info-bank"))))
IBA_T = 'Health Guides Archive for Over-50s, A to Z | TOMfit Info-Bank'
IBA_D = 'All older TOMfit Info-Bank health guides for adults 50+, listed A to Z – supplements, exercise and healthy ageing. Free PDF downloads.'
page('info-bank-archives.html', '/info-bank-archives', IBA_T, IBA_D,
     'info', 'info', src_main('info-bank-archives') + IBJS, IBCSS + LD(PAGE("/info-bank-archives", IBA_T, IBA_D, "CollectionPage"), CRUMB(("Info-Bank", "/info-bank"), ("Archives", "/info-bank-archives"))))

# ------------------------------------------------------------------ PUZZLES
FEATH = '<div class="feat">' + ''.join(f'<a class="fcard" href="/the-app#{a}"><div class="im"><img src="/img/{i}.jpg" alt="{n} page of the TOMfit app" width="520" height="1127" loading="lazy"></div><div class="tx"><span class="gtag">{n}</span><span>{t}</span></div></a>' for n, i, t, a in FEATS) + '</div>'
PZ_T = 'Free Puzzles for Over-50s – Memory Games, Sudoku & Brain Training | TOMfit.app'
PZ_D = 'Free brain-training puzzles for adults 50+: play sudoku, killer sudoku, the flag memory game, picture swap and number crossword now, with word puzzles and matching games coming soon. No sign-up.'
page('puzzles.html', '/puzzles', PZ_T, PZ_D,
     'puzzles', 'puzzles', src_main('puzzles').replace('<!--FEAT-->', FEATH), f'<link rel="stylesheet" href="/assets/puzzles.css?v={V("assets/puzzles.css")}">\n'
     + LD(PAGE("/puzzles", PZ_T, PZ_D, "CollectionPage", hasPart=[{"@id": SITE + "/memory-match#game"}, {"@id": SITE + "/picture-puzzle#game"}, {"@id": SITE + "/number-crossword#game"}, {"@id": SITE + "/sudoku#game"}, {"@id": SITE + "/killer-sudoku#game"}]), CRUMB(("Puzzles", "/puzzles"))))

MM_T = 'Free Flag Memory Game – 100 Flags of the World | TOMfit Puzzles'
MM_D = 'Play a free memory match game with 100 flags from Europe, Asia, Africa, the Americas and Oceania. Turn the cards, find the pairs – 3 levels of brain training for adults 50+. No sign-up.'
page('memory-match.html', '/memory-match', MM_T, MM_D,
     'puzzles', 'puzzles', src_main('memory-match').replace('<!--FEAT-->', FEATH), f'<link rel="stylesheet" href="/assets/memory-match.css?v={V("assets/memory-match.css")}">\n'
     + LD(PAGE("/memory-match", MM_T, MM_D, mainEntity={"@id": SITE + "/memory-match#game"}),
          {"@type": ["WebApplication", "Game"], "@id": SITE + "/memory-match#game", "name": "Memory Match – Flags of the World", "url": SITE + "/memory-match", "description": MM_D,
           "applicationCategory": "GameApplication", "genre": ["Memory game", "Brain training", "Puzzle"], "operatingSystem": "Any (web browser)", "offers": FREE, "isAccessibleForFree": True,
           "numberOfPlayers": {"@type": "QuantitativeValue", "value": 1}, "audience": {"@type": "PeopleAudience", "suggestedMinAge": 50}, "publisher": {"@id": SITE + "/#org"}},
          CRUMB(("Puzzles", "/puzzles"), ("Memory Match", "/memory-match"))))

PP_T = 'Free Picture Puzzle – Swap the Pieces to Rebuild the Picture | TOMfit.app'
PP_D = 'Play a free picture swap puzzle: click two pieces to swap them and rebuild a beautiful picture. 16 or 20 pieces, easy to play for adults 50+. No sign-up.'
page('picture-puzzle.html', '/picture-puzzle', PP_T, PP_D,
     'puzzles', 'puzzles', src_main('picture-puzzle').replace('<!--FEAT-->', FEATH), f'<link rel="stylesheet" href="/assets/memory-match.css?v={V("assets/memory-match.css")}">\n<link rel="stylesheet" href="/assets/picture-puzzle.css?v={V("assets/picture-puzzle.css")}">\n'
     + LD(PAGE("/picture-puzzle", PP_T, PP_D, mainEntity={"@id": SITE + "/picture-puzzle#game"}),
          {"@type": ["WebApplication", "Game"], "@id": SITE + "/picture-puzzle#game", "name": "Picture Swap", "url": SITE + "/picture-puzzle", "description": PP_D,
           "applicationCategory": "GameApplication", "genre": ["Picture puzzle", "Brain training", "Puzzle"], "operatingSystem": "Any (web browser)", "offers": FREE, "isAccessibleForFree": True,
           "numberOfPlayers": {"@type": "QuantitativeValue", "value": 1}, "audience": {"@type": "PeopleAudience", "suggestedMinAge": 50}, "publisher": {"@id": SITE + "/#org"}},
          CRUMB(("Puzzles", "/puzzles"), ("Picture Swap", "/picture-puzzle"))))

NX_T = 'Free Number Crossword – Fill In the Missing Numbers | TOMfit.app'
NX_D = 'Play a free number crossword: fill in the missing numbers so every sum across and down is correct. Easy, medium and hard levels, made for adults 50+. No sign-up.'
page('number-crossword.html', '/number-crossword', NX_T, NX_D,
     'puzzles', 'puzzles', src_main('number-crossword').replace('<!--FEAT-->', FEATH), f'<link rel="stylesheet" href="/assets/memory-match.css?v={V("assets/memory-match.css")}">\n<link rel="stylesheet" href="/assets/picture-puzzle.css?v={V("assets/picture-puzzle.css")}">\n<link rel="stylesheet" href="/assets/number-crossword.css?v={V("assets/number-crossword.css")}">\n'
     + LD(PAGE("/number-crossword", NX_T, NX_D, mainEntity={"@id": SITE + "/number-crossword#game"}),
          {"@type": ["WebApplication", "Game"], "@id": SITE + "/number-crossword#game", "name": "Number Crossword", "url": SITE + "/number-crossword", "description": NX_D,
           "applicationCategory": "GameApplication", "genre": ["Number puzzle", "Brain training", "Puzzle"], "operatingSystem": "Any (web browser)", "offers": FREE, "isAccessibleForFree": True,
           "numberOfPlayers": {"@type": "QuantitativeValue", "value": 1}, "audience": {"@type": "PeopleAudience", "suggestedMinAge": 50}, "publisher": {"@id": SITE + "/#org"}},
          CRUMB(("Puzzles", "/puzzles"), ("Number Crossword", "/number-crossword"))))


SD_CSS = f'<link rel="stylesheet" href="/assets/memory-match.css?v={V("assets/memory-match.css")}">\n<link rel="stylesheet" href="/assets/picture-puzzle.css?v={V("assets/picture-puzzle.css")}">\n<link rel="stylesheet" href="/assets/sudoku.css?v={V("assets/sudoku.css")}">\n'
def SD_JS(data):
    return f'<script src="/assets/{data}?v={V("assets/" + data)}" defer></script>\n<script src="/assets/sudoku.js?v={V("assets/sudoku.js")}" defer></script>\n'
def SDLD(slug, name, t, d):
    return LD(PAGE("/" + slug, t, d, mainEntity={"@id": SITE + "/" + slug + "#game"}),
          {"@type": ["WebApplication", "Game"], "@id": SITE + "/" + slug + "#game", "name": name, "url": SITE + "/" + slug, "description": d,
           "applicationCategory": "GameApplication", "genre": ["Number puzzle", "Brain training", "Puzzle"], "operatingSystem": "Any (web browser)", "offers": FREE, "isAccessibleForFree": True,
           "numberOfPlayers": {"@type": "QuantitativeValue", "value": 1}, "audience": {"@type": "PeopleAudience", "suggestedMinAge": 50}, "publisher": {"@id": SITE + "/#org"}},
          CRUMB(("Puzzles", "/puzzles"), (name, "/" + slug)))
SU_T = 'Free Sudoku – Easy 6-Number and 9-Number Puzzles | TOMfit.app'
SU_D = 'Play free sudoku online: an easy 6-number grid plus medium and hard 9-number puzzles. 100 puzzles with big, clear numbers, made for adults 50+. No sign-up.'
page('sudoku.html', '/sudoku', SU_T, SU_D, 'puzzles', 'puzzles', src_main('sudoku').replace('<!--FEAT-->', FEATH) + SD_JS('sudoku-data.js'), SD_CSS + SDLD('sudoku', 'Sudoku', SU_T, SU_D))
KS_T = 'Free Killer Sudoku – Add Up the Cages | TOMfit.app'
KS_D = 'Play free killer sudoku online: sudoku with a twist, add up each dotted group. 100 medium and hard puzzles with big, clear numbers for adults 50+. No sign-up.'
page('killer-sudoku.html', '/killer-sudoku', KS_T, KS_D, 'puzzles', 'puzzles', src_main('killer-sudoku').replace('<!--FEAT-->', FEATH) + SD_JS('killer-data.js'), SD_CSS + SDLD('killer-sudoku', 'Killer Sudoku', KS_T, KS_D))

# ------------------------------------------------------------------ QUIZZES
QZ_CSS = f'<link rel="stylesheet" href="/assets/memory-match.css?v={V("assets/memory-match.css")}">\n<link rel="stylesheet" href="/assets/quiz.css?v={V("assets/quiz.css")}">\n'
def QZ_JS(data):
    return f'<script src="/assets/quiz-{data}.js?v={V("assets/quiz-" + data + ".js")}" defer></script>\n<script src="/assets/quiz.js?v={V("assets/quiz.js")}" defer></script>\n'
def QZLD(slug, name, t, d):
    return LD(PAGE("/" + slug, t, d, mainEntity={"@id": SITE + "/" + slug + "#game"}),
          {"@type": ["WebApplication", "Game"], "@id": SITE + "/" + slug + "#game", "name": name, "url": SITE + "/" + slug, "description": d,
           "applicationCategory": "GameApplication", "genre": ["Quiz", "Brain training", "Educational"], "operatingSystem": "Any (web browser)", "offers": FREE, "isAccessibleForFree": True,
           "numberOfPlayers": {"@type": "QuantitativeValue", "value": 1}, "audience": {"@type": "PeopleAudience", "suggestedMinAge": 50}, "publisher": {"@id": SITE + "/#org"}},
          CRUMB(("Puzzles", "/puzzles"), (name, "/" + slug)))
QUIZZES = [
 ('presidential-quiz', 'presidents', 'Presidential Quiz', 'Presidential Quiz – US Presidents Trivia, Free | TOMfit.app', 'Free US presidents quiz: 20 questions about famous firsts, quotes and deeds, with a short fact after each answer and a full review of the ones you missed. No sign-up.'),
 ('space-quiz', 'space', 'Space Quiz', 'Space Quiz – Planets, Moons and the Solar System | TOMfit.app', 'Free space quiz: 20 questions about the Sun, planets, dwarf planets and moons, with a short fact after each answer and a full review of the ones you missed. No sign-up.'),
 ('usa-states-quiz', 'usa-states', 'USA States Quiz', 'USA States Quiz – Capitals, Nicknames and Maps | TOMfit.app', 'Free US states quiz: spot the state from its outline and learn capitals, nicknames and landmarks. 20 questions with a review of the ones you missed. No sign-up.'),
 ('elemental-quiz', 'elements', 'Elemental Quiz', 'Elemental Quiz – The Periodic Table Elements | TOMfit.app', 'Free chemical elements quiz: 20 questions about metals, gases and more, with a short fact after each answer and a full review of the ones you missed. No sign-up.'),
]
for _slug, _data, _name, _t, _d in QUIZZES:
    page(_slug + '.html', '/' + _slug, _t, _d, 'puzzles', 'puzzles', src_main(_slug).replace('<!--FEAT-->', FEATH) + QZ_JS(_data), QZ_CSS + QZLD(_slug, _name, _t, _d))

# ------------------------------------------------------------------ TOOLS
TL = [('BMI Calculator', 'tool-bmi', 'bmi-calculator', 'Check whether your weight suits your height – in metric or imperial.', ['Your BMI with a clear colour scale', 'The healthy weight range for your height', 'Good-to-know notes for people over 50']),
      ('My Health Numbers', 'tool-health-numbers', 'my-health-numbers', 'Type in a result from a home test or lab report and see what it means.', ['Blood pressure, blood sugar, HbA1c, cholesterol and more', 'Vitamin D, vitamin B12, ketones, waist and resting pulse', 'UK / EU and US units']),
      ('Unit Converter', 'tool-unit-converter', 'unit-converter', 'Switch between metric and imperial / US units in one tap.', ['Weight, height, distance, speed and temperature', 'Food, kettlebell weights, blood sugar and cholesterol', 'Stones and pounds included'])]
tools = f'''<main id="main" class="pg">
  <div style="display:flex;flex-direction:column;gap:10px;max-width:760px">
    <div class="eyebrow">TOMfit · Tools</div>
    <h1 class="h2">Handy health tools – free, any time</h1>
    <p class="lead">Three simple tools to help you understand your numbers. Free of charge, no sign-up, and nothing you type leaves your device.</p>
  </div>
  <div class="g3 tls" style="gap:24px">{"".join(f'<div class="tcard"><div class="im"><img src="/img/{im}.jpg" alt="{t} preview" width="600" height="900" loading="lazy"></div><div class="tx"><span class="chip">Free</span><h2 style="margin:0;font-size:26px;line-height:1.15;font-weight:800;color:#0b3a85">{t}</h2><p>{d}</p><ul>{"".join(f"<li>{p}</li>" for p in pts)}</ul><a class="btn" href="/tools/{h}" target="_blank" rel="noopener">Open the tool</a></div></div>' for t, im, h, d, pts in TL)}</div>
  <div class="g3 trust">
    <div class="box"><b>Free, any time</b><div>No payment, no account and no sign-up. Use them as often as you like.</div></div>
    <div class="box"><b>Private</b><div>Your numbers stay on your phone or computer. Nothing is sent to us.</div></div>
    <div class="box"><b>Works on any device</b><div>Large, clear buttons on phone, tablet or computer.</div></div>
  </div>
  <p class="small" style="margin:-10px 0 0">The tools give general information only and are not medical advice. If a result worries you, talk to your doctor. <a href="/legal#health">Health notice</a></p>
</main>
'''
TO_T = 'Free BMI Calculator, Blood Pressure & Cholesterol Checker for 50+ | TOMfit.app'
TO_D = 'Free, private health tools for adults over 50: BMI calculator, a checker for blood pressure, blood sugar, HbA1c, cholesterol, vitamin D and B12 results, and a kg–stone–lb unit converter.'
page('tools.html', '/tools', TO_T, TO_D, 'tools', 'tools', tools,
     LD(PAGE("/tools", TO_T, TO_D, "CollectionPage", mainEntity={"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": SITE + "/tools/" + t[2], "name": t[0]} for i, t in enumerate(TL)]}),
        CRUMB(("Tools", "/tools"))))

# ------------------------------------------------------------------ SHOP
PR = [('Brisk walking and basic core exercises after 50', 'guide-book', 17, 'Walk more, build strength and make everyday movement easier. Brisk pace, weekly goals, three strength exercises and a simple combined weekly routine.', 'https://payhip.com/b/Y5toi'),
      ('Kettlebells after 50', 'guide-book', 12, 'A practical guide for your first month of strength training: health checks, buying your first kettlebell, three key moves and a simple progress log.', 'https://payhip.com/b/ijs0r')]
BUNDLE_URL = 'https://payhip.com/b/SBiJl'
CARDS = [('guide-bundle', 'Both guides: Brisk walking and Kettlebells after 50', 'Bundle', '', 'Brisk walk, basic core &amp; kettlebells after 50', '£4.95', '$5.95 · both guides', BUNDLE_URL),
         ('guide-walking', 'First page of Brisk walking and basic core exercises after 50', 'Exercises', ' b', 'Brisk walking and basic core exercises after 50', '£2.95', '$3.95 · 17 pages', PR[0][4]),
         ('guide-kettlebells', 'First page of Kettlebells after 50', 'Exercises', ' b', 'Kettlebells after 50', '£2.95', '$3.95 · 12 pages', PR[1][4])]
ETSY = 'https://www.etsy.com/shop/TOMfitApp'   # TODO: swap each product for its own Etsy listing link
CALS = [('a', 'Collection A', 'Old Town Kraków, Eiffel Tower, Big Ben, Venice and 8 more', ETSY, ETSY),
        ('b', 'Collection B', 'St Peter’s Square, Bruges, Pisa, Neuschwanstein and 8 more', ETSY, ETSY),
        ('c', 'Collection C', 'Royal Castle Warsaw, Sacré-Cœur, Schönbrunn, Charles Bridge and 8 more', ETSY, ETSY)]
PRINTS = [('etsy-puzzle-bundle', 'Christmas Puzzle Bundle', '60 puzzles · A4 + US Letter', 'Bundle', '', '£5.99', ETSY),
          ('etsy-word-search', 'Christmas Word Search', '30 puzzles · A4 + US Letter', 'Puzzles', ' b', '£3.99', ETSY),
          ('etsy-sudoku', 'Christmas Sudoku with jokes', '30 puzzles · A4 + US Letter', 'Puzzles', ' b', '£3.99', ETSY)]
EB = '<span class="ee" aria-hidden="true">↗</span>'
shop = f'''<main id="main" class="pg">
  <div class="shophd">
    <div>
      <div class="eyebrow">TOMfit shop</div>
      <h1 class="h2">Puzzles, printables and guides</h1>
      <p class="lead">Large-print Christmas puzzles, printables and step-by-step guides for adults over 50. Printables are sold safely through our Etsy shop.</p>
    </div>
  </div>

  <section class="shs" aria-labelledby="sh-pr">
    <div class="shh"><h2 id="sh-pr">Printables – download and print at home</h2><p>Big, clear print that is easy on the eyes. Buy once, print as many copies as you like.</p></div>
    <div class="sg sgl">{"".join(f'<div class="sc"><img class="ls" src="/img/{im}.jpg" alt="{E(t)}" width="800" height="600" loading="lazy"><span class="chip{cc}">{ch}</span><h3>{t}</h3><p class="sd">{d}</p><div class="pr">{pr} <small>instant download</small></div><a class="bn" href="{u}" target="_blank" rel="noopener">View on Etsy {EB}</a></div>' for im, t, d, ch, cc, pr, u in PRINTS)}</div>
  </section>

  <section class="shs" aria-labelledby="sh-gd">
    <div class="shh"><h2 id="sh-gd">Guides – instant PDF download</h2><p>Clear, step-by-step guides with pictures, plans and checklists. <b>Both guides £4.95 · $5.95</b> instead of £5.90.</p></div>
    <div class="sg sg3">{"".join(f'<div class="sc"><img src="/img/{im}.jpg" alt="{E(al)}" width="520" height="736" loading="lazy"><span class="chip{cc}">{ch}</span><h3>{t}</h3><div class="pr">{pr} <small>{sm}</small></div><a class="bn" href="{u}" target="_blank" rel="noopener">Buy now</a></div>' for im, al, ch, cc, t, pr, sm, u in CARDS)}</div>
  </section>

  <div class="g2 trust">
    <div class="box"><b>Safe checkout</b><div>Printables: through Etsy. Guides: card or PayPal through Payhip, with the download link emailed to you.</div></div>
    <div class="box"><b>Help with an order</b><div>If a download does not arrive or will not open, email <a href="mailto:hello@tomfit.app">hello@tomfit.app</a> and we will fix it or refund you.</div></div>
  </div>
  <p class="small" style="margin:-10px 0 0">{CURRENCY}</p>
  <p class="small" style="margin:-10px 0 0;font-size:15px">Digital downloads cannot be returned once delivered. <a href="/legal#terms">Terms of sale</a></p>
</main>
'''
SH_T = 'Large-Print Christmas Puzzles, Printables & Guides for Over-50s | TOMfit Shop'
SH_D = 'Large-print Christmas word search and sudoku, and step-by-step walking and kettlebell guides for adults over 50. Instant download.'
def PROD(name, img, desc, price, url):
    return {"@type": "Product", "name": name, "image": SITE + "/img/" + img + ".jpg", "description": desc, "brand": {"@type": "Brand", "name": "TOMfit"}, "category": "Digital download (PDF guide)",
            "offers": {"@type": "Offer", "price": price, "priceCurrency": "GBP", "availability": "https://schema.org/InStock", "url": url, "seller": {"@id": SITE + "/#org"}, "shippingDetails": SHIPPING, "hasMerchantReturnPolicy": RETURNS}}
page('shop.html', '/shop', SH_T, SH_D, 'shop', 'shop', shop, f'<link rel="stylesheet" href="/assets/shop.css?v={V("assets/shop.css")}">\n'
     + LD(PAGE("/shop", SH_T, SH_D, "CollectionPage"), CRUMB(("Shop", "/shop")),
          PROD(PR[0][0] + " (PDF guide)", "guide-walking", PR[0][3], "2.95", PR[0][4]),
          PROD(PR[1][0] + " (PDF guide)", "guide-kettlebells", PR[1][3], "2.95", PR[1][4]),
          PROD("Both guides: Brisk walking and Kettlebells after 50 (PDF bundle)", "guide-bundle", "Both printable guides together: brisk walking with basic core exercises, and kettlebells for beginners over 50.", "4.95", BUNDLE_URL)))

# ------------------------------------------------------------------ LEGAL (body copied from the approved canvas)
import re
src = open(os.path.join(OUT, '_build', 'source', 'Legal.dc.html')).read()
body = re.search(r'<main class="lg"[^>]*>(.*?)</main>', src, re.S).group(1)
body = body.replace('for one article, or any 2 for £4.95 / $5.95.', 'for one guide, or both guides for £4.95 / $5.95.')
body = re.sub(r'<section id="(\w+)" style="[^"]*">', r'<section id="\1">', body)
body = body.replace('<h2 style="margin: 6px 0 4px; font-size: 38px; font-weight: 800; letter-spacing: -0.02em">', '<h2>')
body = body.replace('<p style="color: #33496b">', '<p class="date">')
body = re.sub(r'<div style="font-size: 14px; font-weight: 700; letter-spacing: 0.12em; text-transform: uppercase; color: #1f9d4c">', '<div class="eyebrow g">', body)
body = re.sub(r'<div style="font-size: 14px; font-weight: 700; letter-spacing: 0.12em; text-transform: uppercase; color: #0b4ba8">', '<div class="eyebrow">', body)
body = body.replace('<h2>Important health notice</h2>', '<h1 style="margin:6px 0 4px;font-size:38px;font-weight:800;letter-spacing:-.02em">Important health notice</h1>')
assert 'style="' not in body.replace('style="margin-top: 10px"', '').replace('style="margin:6px 0 4px;font-size:38px;font-weight:800;letter-spacing:-.02em"', ''), re.findall(r'style="[^"]*"', body)
page('legal.html', '/legal', 'Health Notice, Privacy & Terms | TOMfit.app',
     "TOMfit's health notice, privacy policy and terms of sale. Your app data stays on your phone. General information only – not medical advice.",
     'none', 'none', f'<main id="main" class="lg">{body}</main>\n')

# ------------------------------------------------------------------ TEST GUIDE (reached only from the tester install email)
TG_T = 'How to install TOMfit for testing | TOMfit.app'
TG_D = 'Step-by-step guide for TOMfit testers: how to install the TOMfit application on an Android phone.'
page('test-guide.html', '/test-guide', TG_T, TG_D, 'test', 'none', src_main('test-guide'), '<meta name="robots" content="noindex">\n')

# ------------------------------------------------------------------ 404
page('404.html', '/404', 'Page not found | TOMfit.app', 'This page does not exist on tomfit.app.', 'none', 'none',
     '''<main id="main" class="pg" style="text-align:center;align-items:center"><h1 class="h2">Sorry – that page is not here</h1><p class="lead">It may have moved. Try the menu above, or go back to the <a href="/">home page</a>.</p></main>\n''',
     '<meta name="robots" content="noindex">\n')

# ------------------------------------------------------------------ robots, sitemap, headers
open(os.path.join(OUT, '_redirects'), 'w').write('/fun-4u /puzzles 301\n/fun-4u.html /puzzles 301\n/go / 302\n/app / 301\n/app.html / 301\n/articles/fasting-part-2.pdf /info-bank 302\n')
open(os.path.join(OUT, 'robots.txt'), 'w').write(f'User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n')
urls = ['/', '/the-app', '/test-tomfit', '/info-bank', '/info-bank-archives', '/tools', '/shop', '/puzzles', '/memory-match', '/picture-puzzle', '/number-crossword', '/sudoku', '/killer-sudoku', '/presidential-quiz', '/space-quiz', '/usa-states-quiz', '/elemental-quiz', '/legal'] + ['/tools/' + t[2] for t in TL] + [a['pdf'] for a in ARTS]
open(os.path.join(OUT, 'sitemap.xml'), 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
    ''.join(f'  <url><loc>{SITE}{u}</loc><lastmod>{TODAY}</lastmod></url>\n' for u in urls) + '</urlset>\n')
open(os.path.join(OUT, '_headers'), 'w').write('''/*
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  X-Frame-Options: SAMEORIGIN
  Permissions-Policy: camera=(), microphone=(), geolocation=(), interest-cohort=()

/img/*
  Cache-Control: public, max-age=3600

/assets/*
  Cache-Control: public, max-age=3600

/articles/*
  Cache-Control: public, max-age=86400
''')
print('built')
