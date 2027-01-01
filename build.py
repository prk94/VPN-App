"""Builds the site's pages. Run: python3 build.py   (writes next to this file)"""
import os, re, sys
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
ISSUES = "https://github.com/prk94/VPN-App/issues"
DATE = "1 January 2027"
NAME = "VPN - Safe and Secure"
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


def page(file, title, description, body, mast=None, eyebrow=NAME):
    nav = "".join(
        f'<li><a href="{href}"{" aria-current=\"page\"" if href == file else ""}>{label}</a></li>' for href, label in NAV
    )
    home = mast is not None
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
<link rel="icon" href="assets/icon.svg" type="image/svg+xml">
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
<p>"WireGuard" is a registered trademark of Jason A. Donenfeld.</p>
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
<p class="eyebrow">WireGuard® VPN app for Android</p>
<h1>The VPN app that keeps <em>nothing</em> about you.</h1>
<p class="lede">One tap connects your phone to the VPN provider you already trust. No sign-up, no ads, no tracking. Your keys stay on your phone, locked away.</p>
<div class="cta"><span class="store">Coming soon to Google Play</span><a href="#how">See how it works</a></div>
<dl class="facts">
<div><dt>accounts to create</dt><dd>0</dd></div>
<div><dt>ads and trackers</dt><dd>0</dd></div>
<div><dt>tap to connect</dt><dd>1</dd></div>
<div><dt>permissions, all explained</dt><dd>5</dd></div>
</dl>
</div>
<figure class="phone-fig">
<div class="phone" role="img" aria-label="The app's home screen: status Protected, a large Disconnect button, the profile in use, connection time and speed.">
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

page("index.html", f"{NAME}: a private WireGuard VPN app for Android",
     f"{NAME} connects your Android phone to your own VPN provider over WireGuard. No account, no ads, no tracking, and your keys never leave the phone.",
f'''<section class="band">
<div class="wrap">
<div class="band-head">
<div><p class="eyebrow">Why people choose it</p><h2>Simple on the surface. Careful underneath.</h2></div>
<p>Most VPN apps want an account, show ads, or quietly measure what you do. This one was built the other way round: it does one job, and it has nowhere to send your data.</p>
</div>
<dl class="spec">
<div><span>Privacy</span><dt>Nothing to sign up for</dt><dd>No account, no email, no ads, no analytics, no crash reports. The developer runs no server, so there is nothing for the app to report to.</dd></div>
<div><span>Your keys</span><dt>Locked to your phone</dt><dd>Your VPN configuration is encrypted with a key that lives inside Android's secure Keystore. It is left out of cloud backups and never shown on screen after import.</dd></div>
<div><span>Honest status</span><dt>"Protected" means protected</dt><dd>The green status appears only after your server has answered and all traffic runs through the tunnel. If coverage is partial, the app says so.</dd></div>
<div><span>Leak guard</span><dt>No side doors</dt><dd>DNS lookups go through the tunnel, and IPv6 is routed or blocked so it cannot slip around the VPN. Works with Android's Always-on VPN.</dd></div>
<div><span>On the move</span><dt>Picks itself back up</dt><dd>Lose Wi-Fi in the lift? The tunnel waits and reconnects by itself when the network returns, and comes back after Android restarts the app.</dd></div>
<div><span>Profiles</span><dt>Home, work, travel</dt><dd>Save several configurations, give them your own names, and switch between them in two taps.</dd></div>
<div><span>Engine</span><dt>Real WireGuard inside</dt><dd>The tunnel runs on the WireGuard project's own Android library, a modern protocol known for quick connections. The app adds no cryptography of its own.</dd></div>
</dl>
</div>
</section>

<section class="band">
<div class="wrap">
<div class="band-head">
<div><p class="eyebrow">The route</p><h2>Where your traffic goes, and who sees what</h2></div>
<p>A VPN does not make traffic vanish. It changes who can read it. Here is the whole journey, with nothing left out.</p>
</div>
<ol class="route">
<li class="stop"><span class="sees">Holds your keys</span><h3>Your phone</h3><p>The app encrypts everything before it leaves. Your configuration stays here and nowhere else.</p></li>
<li class="stop"><span class="sees">Sees scrambled data only</span><h3>Wi-Fi or mobile network</h3><p>With a full-tunnel profile, the café Wi-Fi or your mobile operator sees only encrypted packets going to your provider.</p></li>
<li class="stop"><span class="sees">Sees where you go</span><h3>Your VPN provider</h3><p>Its server opens the tunnel and sends your traffic on. Pick a provider whose privacy policy you trust.</p></li>
<li class="stop"><span class="sees">See the provider, not you</span><h3>Websites and apps</h3><p>They see your provider's address in place of your own.</p></li>
</ol>
<ul class="legend"><li><i></i>Encrypted by WireGuard</li><li><i></i>Ordinary internet traffic</li></ul>
<p class="offroute"><strong>And the developer of this app?</strong> Not on the route. The app never contacts us, so we could not see your traffic even if we wanted to.</p>
</div>
</section>

<section class="band" id="how">
<div class="wrap">
<div class="band-head">
<div><p class="eyebrow">Getting started</p><h2>Connected in three steps</h2></div>
<p>If you already pay for a VPN that supports WireGuard, or run your own server, you are a couple of minutes away.</p>
</div>
<p class="need"><strong>You bring the VPN provider.</strong> The app does not include a server or a subscription. It works with a WireGuard <code>.conf</code> file from a provider or server you trust.</p>
<div class="how">
<ol class="steps">
<li><div><h3>Download your configuration</h3><p>Sign in to your VPN provider and download its WireGuard <code>.conf</code> file to your phone.</p></div></li>
<li><div><h3>Import it</h3><p>Pick the file in the app. It is checked line by line, then stored encrypted. A broken file is rejected with the reason.</p></div></li>
<li><div><h3>Tap Connect</h3><p>Android asks once for permission to set up a VPN. After that, one tap is all it takes.</p></div></li>
</ol>
<figure class="conf">
<pre aria-hidden="true"><b>[Interface]</b>
PrivateKey = <s>xxxxxxxxxxxxxxxxxxxxxx</s>
Address    = <i>set by your provider</i>
DNS        = <i>set by your provider</i>

<b>[Peer]</b>
PublicKey  = <s>xxxxxxxxxxxxxxxxxxxxxx</s>
Endpoint   = <i>your provider's server</i>
AllowedIPs = 0.0.0.0/0, ::/0</pre>
<figcaption>What a WireGuard file looks like. Yours comes from your provider; the app ships with none.</figcaption>
</figure>
</div>
</div>
</section>

<section class="band dark">
<div class="wrap">
<div class="band-head">
<div><p class="eyebrow">Good to know</p><h2>What we will not promise</h2></div>
<p>Plenty of VPN apps promise the impossible. You should know exactly what you are getting before you install.</p>
</div>
<ul class="limits">
<li><h3>It is an app, not a VPN service</h3><p>Your provider runs the server and has its own privacy policy. This app is the secure door to it.</p></li>
<li><h3>A VPN is not invisibility</h3><p>It hides your traffic from the network you are on. It does not make you anonymous, and no app can promise complete security.</p></li>
<li><h3>The kill switch is Android's</h3><p>Turn on "Always-on VPN" and "Block connections without VPN" in Android's settings to block traffic whenever the VPN is off. The app shows you where.</p></li>
</ul>
</div>
</section>

<section class="band">
<div class="wrap split">
<div><p class="eyebrow">Questions</p><h2>Asked before installing</h2>
<p>More answers, and how to report a problem, are on the <a href="support.html">Support</a> page.</p></div>
<div>
<details open><summary>Do I need a VPN subscription?</summary>
<p>You need access to a WireGuard server: a VPN provider that offers WireGuard configuration files, or a server of your own. The app itself has no subscription.</p></details>
<details><summary>Does the app keep logs of what I do?</summary>
<p>No. It keeps no record of your traffic and sends nothing to the developer. The <a href="privacy.html">Privacy policy</a> lists everything the app stores, all of it on your phone.</p></details>
<details><summary>Which permissions does it ask for?</summary>
<p>Five: internet, network state, two for keeping the VPN running in the background, and notifications for the status notice. No location, contacts, photos, camera or microphone.</p></details>
<details><summary>Can I move my profiles to a new phone?</summary>
<p>Import the configuration files again on the new phone. Profiles are deliberately left out of backups because they contain your private key.</p></details>
<details><summary>Which phones does it work on?</summary>
<p>Phones and tablets running Android 8.0 or later.</p></details>
</div>
</div>
</section>

<section class="band final">
<div class="wrap">
<h2>Your VPN, minus the watching.</h2>
<p>{NAME} is on its way to Google Play. Until then, read exactly what it stores in the <a href="privacy.html">Privacy policy</a>.</p>
<span class="store">Coming soon to Google Play</span>
<ul class="req"><li>Android 8.0 or later</li><li>Works with any WireGuard provider</li><li>No account</li></ul>
</div>
</section>
''', mast=HERO)

# ---------------------------------------------------------------- Privacy
page("privacy.html", "Privacy policy: VPN - Safe and Secure",
     "What the VPN - Safe and Secure Android app stores, what leaves your device, and what the developer receives: nothing.",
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
page("terms.html", "Terms and conditions: VPN - Safe and Secure",
     "The terms that apply to using the VPN - Safe and Secure Android app.",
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
page("support.html", "Support: VPN - Safe and Secure",
     "Common questions about VPN - Safe and Secure for Android and how to report a problem.",
f'''<article class="doc">
<h1>Support</h1>
<p class="meta">Common questions, and how to report a problem.</p>

<h2>Common questions</h2>

<details><summary>Where do I get a configuration file?</summary>
<p>From your VPN provider. Many providers offer a WireGuard configuration download in their account pages. If you run your own WireGuard server, create a peer for your phone and export its <code>.conf</code> file. The app does not supply configurations.</p></details>

<details><summary>The app says the file is not a valid WireGuard configuration.</summary>
<p>The file must be a plain-text WireGuard <code>.conf</code> file with an <code>[Interface]</code> section and at least one <code>[Peer]</code> section, and be smaller than 64 KB. Download it again from your provider, and do not edit it in an app that changes its formatting.</p></details>

<details><summary>It stays on "Connecting" or says the server is not responding.</summary>
<p>The app reports a connection only after the server answers. Check that your subscription is active, that the configuration has not been replaced by a newer one, and that the network you are on allows VPN traffic. Some networks block the UDP port a provider uses.</p></details>

<details><summary>How do I turn on a kill switch?</summary>
<p>Open Android Settings, go to Network and internet, then VPN, tap the gear next to "VPN - Safe and Secure", and turn on "Always-on VPN" and "Block connections without VPN". The names differ slightly between phone makers. With both on, Android blocks traffic whenever the VPN is not connected. The Security and privacy screen in the app can open these settings for you.</p></details>

<details><summary>Why does the app say "Partial coverage" instead of "Protected"?</summary>
<p>Your configuration routes only some traffic through the tunnel. This is a choice made in the configuration (its <code>AllowedIPs</code>). Turn on "Force full tunnel" in the app's settings, or ask your provider for a full-tunnel configuration.</p></details>

<details><summary>Does the app keep logs of what I do?</summary>
<p>No. The app keeps no record of your traffic and sends nothing to the developer. Your VPN provider runs the server and has its own policy. See the <a href="privacy.html">Privacy policy</a>.</p></details>

<details><summary>How do I delete my data?</summary>
<p>Delete a profile in the app to remove its configuration. To remove everything, uninstall the app or clear its data in Android settings. The developer holds no data about you.</p></details>

<details><summary>Can I move my profiles to a new phone?</summary>
<p>Not through backup. Profiles are deliberately left out of Android backups because they contain a private key. Import the configuration files again on the new phone.</p></details>

<h2>Report a problem</h2>
<p>Open an issue in the <a href="{ISSUES}">issue tracker</a>. It helps to include:</p>
<ul>
<li>your phone model and Android version;</li>
<li>the app version, shown on the About screen;</li>
<li>what you did, what you expected and what happened, including any error text.</li>
</ul>
<div class="note"><p><strong>Never post a configuration file or private key.</strong> The issue tracker is public. Anyone holding your private key can use your VPN account.</p></div>

<h2>Report a security problem</h2>
<p>If you believe you have found a security flaw, please do not publish its details. Open an issue that says only that you have a security report, and the developer will arrange a private way to receive it.</p>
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
