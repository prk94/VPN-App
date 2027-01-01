"""Builds the site's pages. Run: python3 build.py   (writes next to this file)"""
import html as htmllib, json, os, re, sys
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
ISSUES = "https://github.com/prk94/VPN-App/issues"
DATE = "1 January 2027"
NAME = "VPN - Safe and Secure"
# The address the site is served from. Change it here if the site moves to its own domain.
BASE = "https://prk94.github.io/VPN-App/"
MODIFIED = "2027-01-01"
PAGES = []
MARK = ('<path fill="rgba(45,212,191,.16)" stroke="#2dd4bf" stroke-width="1.5" stroke-linejoin="round" '
        'd="M12 2.5l7.5 3.2v5.8c0 4.7-3.2 8.900-7.5 10-4.300-1.100-7.500-5.300-7.500-10V5.700L12 2.500z"/>'
        '<path fill="#2dd4bf" d="M12 7.200l3.500 1.500v2.700c0 2.200-1.500 4.200-3.500 4.800-2-.6-3.500-2.600-3.500-4.800V8.700L12 7.200z"/>')
LOGO = f'<svg viewBox="0 0 24 24" aria-hidden="true">{MARK}</svg>'
NAV = [("index.html", "Home"), ("privacy.html", "Privacy policy"), ("terms.html", "Terms"), ("support.html", "Support")]


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", re.sub(r"<[^>]+>", "", text).lower()).strip("-")


def document(body, eyebrow):
    """Splits a document into the dark title block and the reading column with its contents list."""
    h1 = re.search(r"<h1>(.*?)</h1>\n", body)
    meta = re.search(r'<p class="meta">.*?</p>\n', body, re.S)
    rest = body.replace(h1.group(0), "")
    if meta:
        rest = rest.replace(meta.group(0), "")
    heads = []

    def mark(match):
        heads.append(match.group(1))
        return f'<h2 id="{slug(match.group(1))}">{match.group(1)}</h2>'

    rest = re.sub(r"<h2>(.*?)</h2>", mark, rest)
    toc = ""
    if len(heads) > 2:
        items = "".join(f'<li><a href="#{slug(h)}">{re.sub(r"^[0-9]+[.] ", "", h)}</a></li>' for h in heads)
        toc = f'<nav class="toc" aria-label="On this page"><p>On this page</p><ol>{items}</ol></nav>\n'
    mast = (f'<div class="doc-title wrap">\n<p class="eyebrow">{eyebrow}</p>\n<h1>{h1.group(1)}</h1>\n'
            f'{meta.group(0) if meta else ""}</div>')
    main = f'<div class="wrap doc-layout{"" if toc else " plain"}">\n{toc}{rest}</div>'
    return mast, main


def plain(fragment):
    return re.sub(r"\s+", " ", htmllib.unescape(re.sub(r"<[^>]+>", " ", fragment))).strip()


def structured(file, description, body):
    """Search-engine data, taken from what the page itself shows."""
    url = BASE if file == "index.html" else BASE + file
    items = []
    if file == "index.html":
        items.append({"@context": "https://schema.org", "@type": "WebSite", "name": NAME, "url": BASE})
        items.append({
            "@context": "https://schema.org", "@type": "MobileApplication", "name": NAME, "url": BASE,
            "operatingSystem": "Android 8.0 or later", "applicationCategory": "SecurityApplication",
            "description": description, "image": BASE + "assets/og.png",
        })
    faq = re.findall(r"<details[^>]*><summary>(.*?)</summary>(.*?)</details>", body, re.S)
    if faq:
        items.append({
            "@context": "https://schema.org", "@type": "FAQPage", "url": url,
            "mainEntity": [
                {"@type": "Question", "name": plain(q), "acceptedAnswer": {"@type": "Answer", "text": plain(a)}}
                for q, a in faq
            ],
        })
    return "".join(
        f'<script type="application/ld+json">{json.dumps(item, ensure_ascii=False)}</script>\n' for item in items
    )


def page(file, title, description, body, mast=None, eyebrow=NAME):
    nav = "".join(
        f'<li><a href="{href}"{" aria-current=\"page\"" if href == file else ""}>{label}</a></li>' for href, label in NAV
    )
    home = mast is not None
    missing = file == "404.html"
    url = BASE if file == "index.html" else BASE + file
    data = "" if missing else structured(file, description, body)
    if missing:
        seo = '<meta name="robots" content="noindex">\n'
    else:
        PAGES.append(url)
        seo = f'''<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{NAME}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{description}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}assets/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{NAME}: the VPN app that keeps nothing about you">
<meta name="twitter:card" content="summary_large_image">
'''
    if not home:
        mast, body = document(body, eyebrow)
    html = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{description}">
<meta name="theme-color" content="#07101f">
{seo}{data}<link rel="icon" href="assets/icon.svg" type="image/svg+xml">
<link rel="preload" href="assets/fonts/bricolage-grotesque.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="assets/site.css">
</head>
<body class="{"home" if home else "docs"}">
<a class="skip" href="#main">Skip to content</a>
<div class="mast{"" if home else " doc-mast"}">
<header class="site-header">
<div class="wrap">
<a class="brand" href="index.html">{LOGO}<span>{NAME}</span></a>
<nav aria-label="Site"><ul>{nav}</ul></nav>
</div>
</header>
{mast}
</div>
<main id="main">
{body}
</main>
<footer class="site-footer">
<div class="wrap">
<div>
<a class="brand" href="index.html">{LOGO}<span>{NAME}</span></a>
<p>An independent app. It is not affiliated with or endorsed by the WireGuard project or any VPN provider.</p>
</div>
<ul>
<li><a href="privacy.html">Privacy policy</a></li>
<li><a href="terms.html">Terms and conditions</a></li>
<li><a href="support.html">Support</a></li>
</ul>
</div>
</footer>
</body>
</html>
'''
    open(os.path.join(OUT, file), "w").write(html)


# ---------------------------------------------------------------- Home
HERO = f'''<section class="hero wrap">
<div>
<p class="eyebrow">Private VPN app for Android</p>
<h1>The VPN app that keeps <em>nothing</em> about you.</h1>
<p class="lede">Use café, hotel and airport Wi-Fi without strangers reading along. No sign-up, no ads, and nothing about you is ever collected.</p>
<div class="cta"><span class="store">Coming soon to Google Play</span><a href="#how">See how it works</a></div>
<dl class="facts">
<div><dt>accounts to create</dt><dd>0</dd></div>
<div><dt>ads</dt><dd>0</dd></div>
<div><dt>details collected</dt><dd>0</dd></div>
<div><dt>tap to connect</dt><dd>1</dd></div>
</dl>
</div>
<figure class="phone-fig">
<div class="phone" role="img" aria-label="The app's home screen: it says Protected, with one large button to disconnect.">
<div class="p-head"><svg viewBox="0 0 24 24">{MARK}</svg>{NAME}</div>
<div class="p-center">
<div class="p-pill"><i></i>Connected</div>
<div class="p-orb"><div class="p-btn"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"><path d="M12 3.500v8"/><path d="M6.700 6.700a7.500 7.500 0 1 0 10.600 0"/></svg>Disconnect</div></div>
<p class="p-title">Protected</p>
<p class="p-detail">Your traffic is encrypted through My provider.</p>
</div>
<div class="p-card">Profile in use<b>My provider</b></div>
<div class="p-tiles"><div>Connection duration<b>00:12:48</b></div><div>Download<b>2.4 MB/s</b></div></div>
</div>
<figcaption>A drawing of the app's home screen. The figures are examples.</figcaption>
</figure>
</section>'''

page("index.html", f"{NAME} | Private VPN app for Android",
     f"{NAME} is a private VPN app for Android. Stay safe on public Wi-Fi with one tap: no sign-up, no ads, and the app collects nothing about you.",
f'''<section class="band">
<div class="wrap">
<div class="band-head">
<div><p class="eyebrow">Why people choose it</p><h2>Privacy without the catch</h2></div>
<p>Many VPN apps ask you to sign up, show you ads, or quietly keep track of what you do. This one does none of that. It has one job: keeping your connection private.</p>
</div>
<dl class="spec">
<div><span>Public Wi-Fi</span><dt>Safe at the café, hotel and airport</dt><dd>Everything you send is scrambled before it leaves your phone, so people sharing the same Wi-Fi cannot read it.</dd></div>
<div><span>No sign-up</span><dt>Open it and go</dt><dd>No account, no email address, no password to remember. And no ads, ever.</dd></div>
<div><span>Nothing collected</span><dt>We don't know what you do</dt><dd>The app never sends us anything: not the sites you visit, not your name, not your location. There is nothing for us to sell or lose.</dd></div>
<div><span>Honest</span><dt>Green means you are protected</dt><dd>The app says "Protected" only when your connection really is. If something is wrong, it tells you plainly and does not pretend.</dd></div>
<div><span>Reliable</span><dt>Reconnects by itself</dt><dd>Lost signal in a lift or on a train? The app picks the connection back up as soon as your internet returns.</dd></div>
<div><span>Simple</span><dt>One big button</dt><dd>Tap once to connect, tap again to disconnect. Keep separate set-ups for home, work and travel, and switch in two taps.</dd></div>
<div><span>Locked away</span><dt>Your VPN details stay on your phone</dt><dd>They are stored in locked form that only your phone can open, and they are never copied to the cloud.</dd></div>
</dl>
</div>
</section>

<section class="band">
<div class="wrap">
<div class="band-head">
<div><p class="eyebrow">How a VPN protects you</p><h2>Who can see what you do online?</h2></div>
<p>Without a VPN, the Wi-Fi you are on can watch where you go. With one, your connection travels inside a private tunnel. Here is the whole journey.</p>
</div>
<ol class="route">
<li class="stop"><span class="sees">Starts here</span><h3>Your phone</h3><p>The app scrambles everything before it leaves your phone.</p></li>
<li class="stop"><span class="sees">Cannot read it</span><h3>Wi-Fi or mobile network</h3><p>The café Wi-Fi or your mobile company sees only scrambled data passing through.</p></li>
<li class="stop"><span class="sees">Carries it for you</span><h3>Your VPN service</h3><p>It unscrambles your traffic and sends it on, so choose a VPN service you trust.</p></li>
<li class="stop"><span class="sees">See the VPN, not you</span><h3>Websites and apps</h3><p>They see your VPN service's location in place of your own.</p></li>
</ol>
<ul class="legend"><li><i></i>Private tunnel (scrambled)</li><li><i></i>Normal internet</li></ul>
<p class="offroute"><strong>And us, the makers of this app?</strong> We are not on this journey at all. The app never contacts us, so we could not see what you do even if we wanted to.</p>
</div>
</section>

<section class="band" id="how">
<div class="wrap">
<div class="band-head">
<div><p class="eyebrow">Getting started</p><h2>Set up in three steps</h2></div>
<p>It takes a couple of minutes, and you only do it once.</p>
</div>
<div class="how">
<ol class="steps">
<li><div><h3>Get the set-up file from your VPN service</h3><p>Sign in on your VPN service's website and download its set-up file to your phone. It is called a "WireGuard" file.</p></div></li>
<li><div><h3>Open the file in the app</h3><p>Tap Import and choose the file. The app checks it and saves it safely. If something is wrong with the file, it tells you what.</p></div></li>
<li><div><h3>Tap Connect</h3><p>Your phone asks once if the app may set up a VPN. Say OK, and from then on one tap is all it takes.</p></div></li>
</ol>
<div class="needs">
<h3>What you need</h3>
<ul>
<li><strong>An Android phone</strong> running Android 8.0 or newer.</li>
<li><strong>A VPN service.</strong> This app connects you to one; it does not come with one. Many VPN services work: look for "WireGuard" among the options they offer.</li>
<li><strong>Two minutes.</strong></li>
</ul>
</div>
</div>
</div>
</section>

<section class="band dark">
<div class="wrap">
<div class="band-head">
<div><p class="eyebrow">Good to know</p><h2>What we will not promise</h2></div>
<p>Some VPN apps promise the impossible. We would rather you know exactly what you are getting.</p>
</div>
<ul class="limits">
<li><h3>You need your own VPN service</h3><p>This app is the secure door to it. The VPN service itself comes from a company you choose.</p></li>
<li><h3>A VPN does not make you invisible</h3><p>It keeps the network you are on from reading your traffic. It cannot stop websites you log in to from knowing it is you, and no app can promise perfect security.</p></li>
<li><h3>One phone setting makes it stronger</h3><p>Turn on "Always-on VPN" and "Block connections without VPN" in your phone's settings, and the phone blocks the internet whenever the VPN is off. The app shows you where to find it.</p></li>
</ul>
</div>
</section>

<section class="band">
<div class="wrap split">
<div><p class="eyebrow">Questions</p><h2>Asked before installing</h2>
<p>More answers, and how to get help, are on the <a href="support.html">Support</a> page.</p></div>
<div>
<details open><summary>Do I need to pay for a VPN?</summary>
<p>You need a VPN service to connect to, and those are usually paid. The app works with VPN services that offer "WireGuard" set-up files.</p></details>
<details><summary>Can the app see what I do online?</summary>
<p>No. It keeps no record of what you do and sends nothing to us. The <a href="privacy.html">Privacy policy</a> lists the few things the app saves, all of them on your own phone.</p></details>
<details><summary>What does the app ask permission for?</summary>
<p>Only what a VPN needs: using the internet, and showing a notice while the VPN is on. It never asks for your location, contacts, photos, camera or microphone.</p></details>
<details><summary>I got a new phone. What now?</summary>
<p>Install the app and open your set-up file again on the new phone. For your safety, VPN details are not copied through phone backups.</p></details>
<details><summary>Which phones does it work on?</summary>
<p>Phones and tablets running Android 8.0 or newer.</p></details>
</div>
</div>
</section>

<section class="band final">
<div class="wrap">
<h2>Your VPN, minus the watching.</h2>
<p>{NAME} is on its way to Google Play. Until then, you can read exactly what it saves in the <a href="privacy.html">Privacy policy</a>.</p>
<span class="store">Coming soon to Google Play</span>
<ul class="req"><li>Android 8.0 or newer</li><li>No sign-up</li><li>No ads</li></ul>
</div>
</section>
''', mast=HERO)

# ---------------------------------------------------------------- Privacy
page("privacy.html", f"Privacy policy | {NAME}",
     f"The privacy policy of the {NAME} Android VPN app: no account, no ads, no tracking, and nothing is sent to the developer.",
f'''<article class="doc">
<h1>Privacy policy</h1>
<p class="meta">Effective {DATE}. This policy covers the Android app "VPN - Safe and Secure" (package <code>com.safesecurevpn</code>), called "the app" below, and this website.</p>

<h2>Summary</h2>
<ul>
<li>The developer of the app does not collect, receive, sell or share any personal data through the app.</li>
<li>The app has no account, no advertising, no analytics and no crash reporting.</li>
<li>The developer runs no VPN server and no other server that the app contacts.</li>
<li>Everything the app saves stays on your device, encrypted.</li>
<li>Your VPN traffic goes to the server named in the configuration you import. That server belongs to your VPN provider, and the provider's own privacy policy applies to it.</li>
</ul>

<h2>Who is responsible</h2>
<p>The app is published by an independent developer (GitHub: prk94). You can reach the developer through the <a href="{ISSUES}">issue tracker of this website's repository</a>. Please do not post private keys or configuration files there.</p>

<h2>Data the app stores on your device</h2>
<div class="table-scroll">
<table>
<thead><tr><th scope="col">Data</th><th scope="col">Why</th><th scope="col">How it is kept</th></tr></thead>
<tbody>
<tr><td>WireGuard configurations you import: private key, server address and public key, tunnel addresses, DNS servers, routes</td><td>To set up the VPN tunnel you ask for</td><td>Encrypted with AES-256-GCM. The encryption key is created in the Android Keystore and cannot be exported from it.</td></tr>
<tr><td>The name you give each profile, and which profile is selected</td><td>To show and choose your profiles</td><td>On the device, in the app's private storage</td></tr>
<tr><td>Your settings in the app</td><td>To remember your choices</td><td>On the device, in the app's private storage</td></tr>
<tr><td>Whether a VPN connection was wanted</td><td>To bring the tunnel back after Android restarts the app</td><td>On the device, in the app's private storage</td></tr>
</tbody>
</table>
</div>
<p>This data is excluded from Android cloud backup and from device-to-device transfer. The app does not send it to the developer or to anyone else.</p>
<p>Connection time and the amount of data sent and received are shown on screen while you are connected. They are not saved and not sent anywhere.</p>

<h2>Data the developer receives</h2>
<p>None. The app contains no code that sends information to the developer.</p>

<h2>What leaves your device</h2>
<ul>
<li><strong>Your VPN traffic.</strong> While connected, your internet traffic is encrypted and sent to the VPN server in your configuration. The operator of that server can see the traffic that leaves it and the IP address you connect from. The app cannot check what that operator records.</li>
<li><strong>A DNS lookup of the server's name.</strong> If your configuration names the server by host name and not by IP address, the name is looked up through the network you are on before the tunnel exists. With the setting "Recover from server address changes" turned on (it is off by default), the name is looked up again if the server stops answering. That network and its DNS resolver can therefore see which VPN server name you use.</li>
</ul>
<p>The app makes no other network requests.</p>

<h2>How the app uses Android's VPN service</h2>
<p>The app uses Android's <code>VpnService</code> to create a device-level tunnel to the WireGuard server you chose. This is the app's core function. The app does not use the VPN service to collect personal data, and does not redirect or alter your traffic for advertising or any other commercial purpose.</p>

<h2>Permissions</h2>
<div class="table-scroll">
<table>
<thead><tr><th scope="col">Permission</th><th scope="col">Purpose</th></tr></thead>
<tbody>
<tr><td>VPN connection (asked by Android when you first connect)</td><td>Create the tunnel</td></tr>
<tr><td>Internet</td><td>Send WireGuard packets to your VPN server</td></tr>
<tr><td>Network state</td><td>Notice when Wi-Fi or mobile data changes, to keep or restore the tunnel</td></tr>
<tr><td>Foreground service</td><td>Keep the VPN running while the app is in the background</td></tr>
<tr><td>Notifications</td><td>Show the VPN status notification</td></tr>
</tbody>
</table>
</div>
<p>The app does not ask for your location, contacts, photos, microphone, camera, phone number, or the list of installed apps. Files are chosen through Android's own file picker, so the app can read only the file you pick.</p>

<h2>Diagnostic logs</h2>
<p>The app writes short technical lines to Android's system log on your device, such as state changes and error codes. These lines do not contain private keys, configuration contents or profile names. They stay on the device unless you choose to share them.</p>

<h2>Keeping and deleting data</h2>
<ul>
<li>Deleting a profile in the app removes its stored configuration.</li>
<li>Clearing the app's data in Android settings, or uninstalling the app, removes everything the app stored.</li>
<li>The developer holds no data about you, so there is nothing for the developer to delete.</li>
</ul>

<h2>Security</h2>
<p>The app relies on the WireGuard protocol and the Android Keystore to protect your traffic and your stored configurations. No software can guarantee complete security, and this app does not claim to. A device that is compromised or rooted can expose data that the app protects on an intact device.</p>

<h2>Children</h2>
<p>The app is not directed at children under 13, and the developer does not knowingly collect data from anyone, including children.</p>

<h2>Other parties</h2>
<ul>
<li><strong>Your VPN provider.</strong> It operates the server and has its own privacy policy.</li>
<li><strong>Google Play.</strong> If you install the app from Google Play, Google handles the download and updates under Google's privacy policy.</li>
<li><strong>This website.</strong> It is hosted on GitHub Pages. GitHub may record technical information such as the IP addresses of visitors under GitHub's privacy statement. The site itself sets no cookies and loads no analytics, advertising or third-party scripts.</li>
</ul>

<h2>Changes to this policy</h2>
<p>If the app changes in a way that affects this policy, the policy will be updated on this page and its effective date will change. Earlier versions remain visible in the history of this website's public repository.</p>

<h2>Contact</h2>
<p>Questions about this policy can be raised in the <a href="{ISSUES}">issue tracker</a>.</p>
</article>
''')

# ---------------------------------------------------------------- Terms
page("terms.html", f"Terms and conditions | {NAME}",
     f"The terms and conditions for using the {NAME} VPN app on Android.",
f'''<article class="doc">
<h1>Terms and conditions</h1>
<p class="meta">Effective {DATE}. These terms apply to the Android app "VPN - Safe and Secure" (package <code>com.safesecurevpn</code>), called "the app" below.</p>
<p>By installing or using the app you agree to these terms. If you do not agree, do not use the app.</p>

<h2>1. What the app is</h2>
<p>The app is a client for WireGuard VPN connections. It connects your device to a VPN server using a configuration that you supply. The app does not include a VPN server, a subscription or any VPN service. The developer of the app does not operate the servers you connect to.</p>

<h2>2. Your VPN provider</h2>
<ul>
<li>You are responsible for obtaining a valid configuration from a VPN provider or server that you are allowed to use.</li>
<li>Your relationship with that provider, including its prices, terms and privacy policy, is between you and the provider.</li>
<li>The developer is not responsible for the availability, speed, security, logging or conduct of any VPN provider or server.</li>
</ul>

<h2>3. Permission to use the app</h2>
<p>You may install and use the app on Android devices you own or control, for personal or business use. You may not sell the app, present it as your own, or use its name or icon in a way that suggests you are its developer.</p>
<p>The app includes open-source components. Each of them stays under its own licence, and nothing in these terms limits the rights those licences give you.</p>

<h2>4. Acceptable use</h2>
<p>You agree to use the app only in ways that are lawful where you are. In particular, you agree not to use the app to:</p>
<ul>
<li>break the law, or infringe the rights of other people;</li>
<li>gain access to systems, networks or data without authorisation;</li>
<li>send malware or spam, or take part in attacks on any network or service;</li>
<li>get around the terms of a network or service that you have agreed to.</li>
</ul>
<p>Using a VPN is restricted or regulated in some countries. Checking and following the rules that apply to you is your responsibility.</p>

<h2>5. Your configurations and keys</h2>
<p>Configurations contain a private key. Keep configuration files safe and do not share them. The app stores imported configurations on your device only, and the developer cannot recover a configuration or key that you delete or lose.</p>

<h2>6. Limits of protection</h2>
<ul>
<li>A VPN protects traffic between your device and the VPN server. It does not make you anonymous and does not protect you from malware, phishing or tracking by the sites and apps you use.</li>
<li>Traffic can travel outside the VPN while the tunnel is not connected, unless you turn on "Always-on VPN" and "Block connections without VPN" in Android's settings. That protection is provided by Android, not by the app.</li>
<li>No software is free of faults, and the app does not promise complete security.</li>
</ul>

<h2>7. No warranty</h2>
<p>The app is provided "as is" and "as available", without warranties of any kind, whether express or implied, including warranties of merchantability, fitness for a particular purpose and non-infringement, as far as the law allows. The developer does not promise that the app will work without interruption or error, or that it will work with every provider, device or Android version.</p>

<h2>8. Limitation of liability</h2>
<p>As far as the law allows, the developer is not liable for any indirect, incidental, special or consequential loss, or for loss of data, profits or business, arising from your use of the app or from being unable to use it. This includes loss caused by a VPN provider, by a failed or interrupted connection, or by traffic that travelled outside the tunnel.</p>
<p>Nothing in these terms excludes or limits liability that cannot be excluded or limited under the law that applies to you, or takes away rights you have as a consumer.</p>

<h2>9. Updates and availability</h2>
<p>The developer may update, change or stop offering the app at any time. Updates may be needed for the app to keep working.</p>

<h2>10. Ending these terms</h2>
<p>You can stop using the app at any time by uninstalling it, which also removes the data it stored. Your permission to use the app ends if you break these terms.</p>

<h2>11. Trademarks</h2>
<p>"WireGuard" is a registered trademark of Jason A. Donenfeld. The app is an independent client and is not affiliated with or endorsed by the WireGuard project. Android and Google Play are trademarks of Google LLC.</p>

<h2>12. Privacy</h2>
<p>The <a href="privacy.html">Privacy policy</a> describes what the app stores and what leaves your device.</p>

<h2>13. Changes to these terms</h2>
<p>These terms may be updated. The new version will be published on this page with a new effective date. If you keep using the app after a change, the updated terms apply to you.</p>

<h2>14. Contact</h2>
<p>Questions about these terms can be raised in the <a href="{ISSUES}">issue tracker</a>.</p>
</article>
''')

# ---------------------------------------------------------------- Support
page("support.html", f"Help and support | {NAME}",
     f"Help with the {NAME} VPN app for Android: how to set up, fix connection problems, turn on Always-on VPN and contact us.",
f'''<article class="doc">
<h1>Help and support</h1>
<p class="meta">Quick answers to the things people ask most. If yours is not here, write to us at the bottom of the page.</p>

<h2>Setting up</h2>

<details><summary>What do I need before I start?</summary>
<p>A VPN service. This app connects you to one; it does not come with one. Choose a VPN service that offers "WireGuard", then download its set-up file from its website.</p></details>

<details><summary>Where do I find the set-up file?</summary>
<p>Sign in on your VPN service's website and look for "WireGuard" or "manual set-up" in your account. Download the file to your phone, then open the app, tap Import and choose it. If you cannot find the file, your VPN service's help team can point you to it.</p></details>

<details><summary>The app says my file is not valid.</summary>
<p>The file is probably damaged or is the wrong kind. Download a fresh copy from your VPN service and import it again. Do not open and re-save it in another app first, because that can change the file.</p></details>

<details><summary>Can I save more than one VPN?</summary>
<p>Yes. Import each set-up file, give each one a name such as "Home" or "Travel", and pick the one you want before you connect.</p></details>

<h2>Connecting</h2>

<details><summary>It keeps saying "Connecting" or "Server not responding".</summary>
<p>The app shows "Protected" only when your VPN service has really answered. Three things to check:</p>
<p>1. Is your internet working without the VPN?<br>2. Is your VPN subscription still active?<br>3. Try another Wi-Fi or mobile data. Some networks, such as offices and hotels, block VPNs.</p>
<p>If it still does not connect, download a fresh set-up file from your VPN service.</p></details>

<details><summary>Why does it say "Partial coverage" and not "Protected"?</summary>
<p>Your set-up file sends only some of your traffic through the VPN. To protect everything, open Settings in the app and turn on "Force full tunnel".</p></details>

<details><summary>How do I stop the internet working when the VPN is off?</summary>
<p>Your phone can do this for you. Open your phone's Settings, go to Network and internet, then VPN, and tap the gear next to "{NAME}". Turn on "Always-on VPN" and "Block connections without VPN". The names can differ a little between phone makers. The Security and privacy screen in the app takes you straight there.</p></details>

<details><summary>The VPN turned off by itself.</summary>
<p>Some phones close apps to save battery. Open the app again and it reconnects. To make this rare, turn on "Always-on VPN" as described above.</p></details>

<h2>Privacy</h2>

<details><summary>Does the app keep a record of what I do?</summary>
<p>No. The app keeps no record of what you do online and sends nothing to us. Your VPN service carries your traffic and has its own rules, so choose one you trust. See the <a href="privacy.html">Privacy policy</a>.</p></details>

<details><summary>How do I delete everything the app has saved?</summary>
<p>Delete a saved VPN inside the app to remove it. To remove everything, uninstall the app. We hold nothing about you, so there is nothing more to delete.</p></details>

<details><summary>I got a new phone. How do I move my VPN?</summary>
<p>Install the app on the new phone and import your set-up file again. For your safety, VPN details are not copied through phone backups.</p></details>

<h2>Contact us</h2>
<p>Write to us on our <a href="{ISSUES}">public help board</a>. So we can help quickly, tell us:</p>
<ul>
<li>your phone model and Android version;</li>
<li>the app version, shown on the About screen;</li>
<li>what you did and what happened, with any message the app showed.</li>
</ul>
<div class="note"><p><strong>Never share your set-up file.</strong> The help board is public, and anyone who has your file can use your VPN account.</p></div>
<p>Found a security problem? Please do not post the details publicly. Write only that you have a security report, and we will arrange a private way to receive it.</p>
</article>
''')

page("404.html", "Page not found: VPN - Safe and Secure", "There is no page at this address.",
'''<article class="doc">
<h1>Page not found</h1>
<p>There is no page at this address. Go to the <a href="index.html">home page</a>.</p>
</article>
''')
ICON = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" rx="8" fill="#07101f"/>'
        f'<g transform="translate(4 4)">{MARK}</g></svg>\n')
open(os.path.join(OUT, "assets", "icon.svg"), "w").write(ICON)

SITEMAP = "".join(f"<url><loc>{u}</loc><lastmod>{MODIFIED}</lastmod></url>\n" for u in PAGES)
open(os.path.join(OUT, "sitemap.xml"), "w").write(
    f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{SITEMAP}</urlset>\n'
)
open(os.path.join(OUT, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\n\nSitemap: {BASE}sitemap.xml\n")
