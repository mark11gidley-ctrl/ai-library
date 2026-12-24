# Chapter 4: Burp Suite workflows


Burp Suite is where most manual web testing happens: you watch real traffic, pick out an interesting request, change it by hand, and repeat until you understand how the server reacts. This chapter covers the tools in the order you use them.

## 4.1 Set the scope first

Before anything else, tell Burp what you are allowed to test. In **Target > Scope settings**, add your lab's address (for example `http://127.0.0.1:5000`) and nothing else. Then, in **Proxy > HTTP history**, open the filter bar and choose **Show only in-scope items**. Two things follow. Your history stays readable, because browser telemetry and other sites disappear from it. And Burp's active tools warn you if you try to send something outside scope, which is a real safeguard in bug bounty work, where scope mistakes are the most common way honest researchers get into trouble.

## 4.2 Proxy: watch and intercept

With the built-in browser open, click through the whole application as a normal user: register, log in, search, add items to a basket, change your profile, upload a file. Every request lands in **HTTP history**. Use the columns to sort by method, status, length and MIME type. Requests with parameters, `POST` bodies and JSON APIs are the ones to study first.

**Intercept** holds each request until you forward or drop it, so you can edit it in flight. Leave interception off most of the time; it is slow. Turn it on when you need to change something the browser generates, such as a value set by front-end JavaScript just before submission.

**Match and replace** rules (in proxy settings) rewrite traffic automatically, for example replacing your low-privilege cookie with another account's to test access control across a whole browsing session.

## 4.3 Repeater: the heart of manual testing

Right-click any request and choose **Send to Repeater**. Repeater shows the raw request on the left and the response on the right. Change anything, click **Send**, compare. This is where you will spend most of your time.

A worked example against the Chapter 6 lab shows the rhythm:

1. Start the lab with `python run_lab.py sqli` and open `http://127.0.0.1:5000/products?category=Gifts` through Burp's browser.
2. The lab has no HTML login form, so send one request with curl through the proxy: `curl -x http://127.0.0.1:8080 -d "username=alice&password=wrong" http://127.0.0.1:5000/login`. It appears in HTTP history with a `401` response.
3. Send it to Repeater. Change `username=alice` to `username=alice'` and send. The response becomes a `500` with a database error that includes the SQL query. You have learned that your input reaches SQL unescaped.
4. Change it to `username=admin'--` and send. The response is `200` with `"role": "admin"`. Chapter 6 explains why.

Useful Repeater habits:

- **Name your tabs** ("login sqli", "invoice idor") so you can find them later.
- Use the **Inspector** panel on the right to edit parameters, cookies and headers decoded, and to see URL-encoded values in readable form.
- Select text and press **Ctrl+U** (or right-click **Convert selection**) to URL-encode payloads that contain spaces, `&` or `#`. A forgotten encoding is the most common reason a payload "does not work".
- **Group tabs** and send the group in sequence or in parallel. Parallel sending over HTTP/2 uses PortSwigger's single-packet technique to land requests almost simultaneously, which is how you test race conditions (Chapter 15) ([PortSwigger](https://portswigger.net/research/the-single-packet-attack-making-remote-race-conditions-local)).

## 4.4 Intruder: controlled automation

Intruder sends many variations of one request. You mark positions with `§` symbols and choose payload lists. It has four attack types:

| Attack type | Positions and payloads | Typical use |
| --- | --- | --- |
| Sniper | One list, tried in each position in turn | Fuzzing one parameter at a time |
| Battering ram | One list, same value in all positions at once | A value repeated in two places |
| Pitchfork | One list per position, stepped together | Username and password pairs |
| Cluster bomb | One list per position, every combination | Small brute-force grids |

In Community Edition, Intruder is a demo version that runs slowly. That is rarely a problem in a lab and is a useful brake in real testing: most bug bounty programs ban high-volume automated attacks, and a throttled tool keeps you polite. When you do automate, sort the results by status code and response length; the odd one out is usually the finding.

**Lab walkthrough: brute force in DVWA.** With DVWA at Low security, open the Brute Force page and submit any username and password. In HTTP history, find the `GET` request carrying `username` and `password` and send it to Intruder. Mark the password value as the only position, load a short list of common passwords, and start the attack. One response differs in length from the rest; it contains the success message. Now set DVWA to High and look at the source: it adds an anti-CSRF token that changes on every request, so a plain Intruder run fails. Defences like this slow automation, but Chapter 10 explains the real fix: rate limiting, strong passwords and multi-factor authentication.

## 4.5 Decoder, Comparer and Sequencer

- **Decoder** converts between URL encoding, HTML entities, Base64, hex and more, and chains them. Paste a cookie, choose **Decode as Base64**, and see what the application stores in it.
- **Comparer** highlights differences between two responses or requests, word by word or byte by byte. It shows why one login attempt behaved differently from another, or what changed between two users' views of the same page.
- **Sequencer** collects many tokens, such as session IDs or password-reset tokens, and runs statistical tests on their randomness. A token that fails is a lead worth chasing (Chapter 10).

## 4.6 Extensions

The BApp Store adds community-built extensions. A few earn their place in most web testers' setups:

- **Autorize** replays each request you make with a second, lower-privileged session and flags responses that look identical, which speeds up access control testing (Chapter 9).
- **JWT Editor** decodes, edits and re-signs JSON Web Tokens (Chapter 10).
- **Param Miner** guesses hidden parameters and headers.
- **Logger++** gives a searchable log of all traffic, including from other tools.
- **Turbo Intruder** sends large numbers of requests with precise timing, including race-condition attacks.

Some extensions need Professional Edition; the BApp Store page for each one says so. Install only what you need, from the official store.

## 4.7 A working rhythm

Experienced testers settle into a loop: browse a feature normally with the proxy on, study its requests in HTTP history, take the interesting ones to Repeater, form a hypothesis ("this ID is not checked against my session"), test it with the smallest possible change, and record what you learned. Intruder and extensions come in only after manual testing shows where automation will pay off. Take notes as you go: request, response, what you changed and why. Those notes become your report (Chapter 18).

## 4.8 Exercises

1. Add only `http://127.0.0.1:5000` to Burp's scope, enable the in-scope filter, and browse to an external site in the same browser. Confirm it is hidden from history.
2. Using Repeater on the Chapter 8 lab (`python run_lab.py xss`), send `/search?q=<b>hi</b>` to the vulnerable and the fixed versions (run them on two ports). Use Comparer to show exactly how the responses differ.
3. Decode this value in Decoder and say what it is: `eyJ1c2VyIjoiYWxpY2UiLCJyb2xlIjoidXNlciJ9`.
4. Which Intruder attack type would you use to try ten known username-and-password pairs, and why not Cluster bomb?
