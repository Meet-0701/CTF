import hashlib, sys
from datetime import datetime
import database

def sha256_flag(flag_text):
    return hashlib.sha256(flag_text.encode("utf-8")).hexdigest()

CHALLENGES = [
    {"name":"Hidden Welcome","category":"Web","points":50,"difficulty":1,
     "description":"TechCore Systems has a public welcome page for new employees. Rumor has it a developer left something behind in the page source code before it went live. Inspect the page carefully - not everything visible is shown on screen.",
     "hints":[{"text":"Browsers let you view the full HTML of any page you visit. There is a keyboard shortcut for it.","point_deduction":5},{"text":"Try Ctrl+U (or Cmd+Option+U on Mac) to open the page source.","point_deduction":10},{"text":"Once the source is open, search with Ctrl+F for HTML comment tags.","point_deduction":10}],
     "flag":"flag{html_comments_are_not_hidden}","resource_link":""},
    {"name":"Curious Robots","category":"Web","points":50,"difficulty":1,
     "description":"Every website tells search engine bots which pages to avoid indexing. But that instruction file is public - meaning it can accidentally reveal the very paths it was trying to hide. See what TechCore did not want indexed.",
     "hints":[{"text":"Search engines read instructions from a specific file every website hosts at its root.","point_deduction":5},{"text":"Try appending /robots.txt to the challenge base URL.","point_deduction":10},{"text":"Look for a Disallow line - then visit that path directly.","point_deduction":10}],
     "flag":"flag{r0b0ts_txt_reveals_secrets}","resource_link":""},
    {"name":"Strange Text","category":"Crypto","points":75,"difficulty":1,
     "description":"An intercepted internal memo from TechCore looks like gibberish: ZmxhZ3tiYXNlNjRfaXNfbm90X2VuY3J5cHRpb259. It is not encrypted - it is just encoded. Decode it to read the real message.",
     "hints":[{"text":"This string only contains letters, numbers, plus and slash - that is a strong clue about the encoding used.","point_deduction":5},{"text":"Try an online tool like CyberChef and look for a From Base64 operation.","point_deduction":10},{"text":"Paste the string into the Input box and drag From Base64 into the Recipe.","point_deduction":10}],
     "flag":"flag{base64_is_not_encryption}","resource_link":""},
    {"name":"Hidden Details","category":"Forensics","points":100,"difficulty":2,
     "description":"An image recovered from a compromised employee laptop looks completely ordinary. But every photo carries hidden metadata - camera info, timestamps, and sometimes notes. Dig into the image metadata.",
     "hints":[{"text":"Image files carry an invisible data layer called EXIF metadata. A specific command-line tool can read it.","point_deduction":5},{"text":"Try running exiftool followed by the image filename in a terminal.","point_deduction":10},{"text":"Scan the output carefully - check fields like Comment or Description.","point_deduction":15}],
     "flag":"flag{metadata_tells_the_truth}","resource_link":""},
    {"name":"Broken Login","category":"Web","points":100,"difficulty":2,
     "description":"TechCore internal staff portal has a login form that looks standard - but its authentication check has a classic flaw. You do not need a real password to get in.",
     "hints":[{"text":"Try typing a single quote into the username field and see what error appears.","point_deduction":10},{"text":"SQL treats -- as the start of a comment - anything after it is ignored by the database.","point_deduction":15},{"text":"Try entering: admin followed by space dash dash, with anything in the password field.","point_deduction":15}],
     "flag":"flag{sql1_byp4ss_login}","resource_link":""},
    {"name":"Hidden Archive","category":"Steganography","points":100,"difficulty":2,
     "description":"An image file recovered from the breach is suspiciously large for its dimensions. Something might be hiding inside it - literally appended to the file itself.",
     "hints":[{"text":"A tool exists that scans files for other file signatures embedded inside them.","point_deduction":10},{"text":"Try running binwalk on the image file to see what it detects.","point_deduction":10},{"text":"Use binwalk -e to automatically extract anything found - then check the extracted folder for an archive.","point_deduction":15}],
     "flag":"flag{st3g0_zip_inside_image}","resource_link":""},
    {"name":"Suspicious Script","category":"Malware","points":100,"difficulty":2,
     "description":"A .bat file was found running quietly on an infected machine. Never run an unknown file - analyze it first. Open it in a text editor and figure out what it actually does.",
     "hints":[{"text":"Right-click the file and choose Edit or Open With Notepad - never double-click an unknown script.","point_deduction":5},{"text":"Look for lines starting with set - they define variables that get combined later.","point_deduction":15},{"text":"Manually trace each variable value and concatenate them in the order they are combined.","point_deduction":15}],
     "flag":"flag{st4tic_4nalysis_wins}","resource_link":""},
    {"name":"Vulnerable Search","category":"Web","points":125,"difficulty":3,
     "description":"TechCore internal product search does not sanitize its input. A well-crafted query might return a lot more than just search results.",
     "hints":[{"text":"Start by entering a single quote in the search box and observe what happens.","point_deduction":10},{"text":"Try adding a condition after the broken query that is always true.","point_deduction":15},{"text":"OR 1=1 is a classic SQL injection payload - try variations of it in the search field.","point_deduction":15}],
     "flag":"flag{union_select_all_the_things}","resource_link":""},
    {"name":"Greeting Page","category":"Web","points":125,"difficulty":3,
     "description":"A simple page greets visitors by name saying Hello followed by the input. It reflects whatever you type directly into the page. What happens if your name is not really a name?",
     "hints":[{"text":"Try entering a simple HTML bold tag in the name field and see if it renders as bold text.","point_deduction":10},{"text":"If HTML renders, JavaScript might execute too - what tag runs JavaScript in a browser?","point_deduction":15},{"text":"Try entering a script tag with alert(1) in the input field.","point_deduction":15}],
     "flag":"flag{xss_alert_box_escape}","resource_link":""},
    {"name":"Upload Trick","category":"Web","points":125,"difficulty":3,
     "description":"TechCore portal accepts profile picture uploads but blocks .php files outright. The check however only looks at part of the filename.",
     "hints":[{"text":"The server only checks the file extension - and specifically only the very last one.","point_deduction":10},{"text":"Can a filename have more than one extension? What would shell.php.jpg look like to a checker that only reads the last extension?","point_deduction":15},{"text":"Rename your file to something like flag.php.jpg before uploading.","point_deduction":15}],
     "flag":"flag{file_upload_bypass_php}","resource_link":""},
    {"name":"Cookie Manipulation","category":"Web","points":100,"difficulty":2,
     "description":"After logging in, TechCore portal seems to remember your role using something stored right in your browser. If the server is not double-checking that value server-side, maybe you can change it yourself.",
     "hints":[{"text":"Open your browser DevTools with F12, go to the Application tab, and look under Cookies.","point_deduction":10},{"text":"Look for a cookie whose name suggests it tracks your role or permission level.","point_deduction":10},{"text":"Double-click the cookie value to edit it directly - try changing it to admin and refresh the page.","point_deduction":15}],
     "flag":"flag{c00kie_m0nster_admin}","resource_link":""},
    {"name":"Caesar Cipher","category":"Crypto","points":75,"difficulty":1,
     "description":"An old-fashioned cipher was used to scramble a message in the breach logs: synt{whyvhf_fnvq_ebgngr_13}. This encoding method is over 2000 years old.",
     "hints":[{"text":"This is a classical substitution cipher where each letter is shifted by a fixed amount in the alphabet.","point_deduction":5},{"text":"The most common shift used in puzzles like this is exactly half the alphabet length which is 13.","point_deduction":10},{"text":"Try a ROT13 decoder or CyberChef ROT13 Brute Force operation.","point_deduction":10}],
     "flag":"flag{julius_said_rotate_13}","resource_link":""},
    {"name":"Hidden Admin Panel","category":"Web","points":125,"difficulty":3,
     "description":"Your TechCore profile loads at a URL like id=42 which is your own account ID. The server does not seem to check whether you are allowed to view other IDs.",
     "hints":[{"text":"Note your own ID in the URL, then try changing it to nearby numbers.","point_deduction":10},{"text":"Admin accounts are often among the very first created - try very low numbers like 1 or 0.","point_deduction":15},{"text":"Also try unusually high or round numbers like 99 or 100.","point_deduction":15}],
     "flag":"flag{idor_url_param_bypass}","resource_link":""},
    {"name":"PCAP Analysis","category":"Forensics","points":150,"difficulty":3,
     "description":"Network traffic captured during the breach is provided as a .pcap file. Somewhere in that traffic, in plain HTTP, a flag was transmitted.",
     "hints":[{"text":"Wireshark can open .pcap files - but thousands of packets is too many to scan manually. Use a filter.","point_deduction":10},{"text":"Type http in the filter bar to show only HTTP traffic.","point_deduction":15},{"text":"Right-click an HTTP packet and choose Follow then HTTP Stream to read the full conversation as text.","point_deduction":15}],
     "flag":"flag{w1resh4rk_http_stream}","resource_link":""},
    {"name":"Reverse Intro","category":"Reverse Engineering","points":150,"difficulty":3,
     "description":"A compiled binary crackme.exe was recovered from the attacker tools. You do not need to run it and you should not. Somewhere in its raw bytes readable text survived compilation.",
     "hints":[{"text":"A command-line tool can extract all human-readable text from any binary file with no execution required.","point_deduction":10},{"text":"Try running strings followed by the binary filename.","point_deduction":15},{"text":"The output will be long - pipe it through grep for flag to filter the noise.","point_deduction":15}],
     "flag":"flag{strings_reveal_secrets}","resource_link":""},
]

def main():
    if not database.db_connected:
        print("[ERROR] Could not connect to MongoDB. Check your .env file.")
        sys.exit(1)
    db = database.get_db()
    col = db["challenges"]
    inserted = 0
    skipped = 0
    print(f"Seeding {len(CHALLENGES)} challenges into challenges collection...")
    for ch in CHALLENGES:
        if col.find_one({"name": ch["name"]}):
            print(f"  [SKIP]   {ch['name']}")
            skipped += 1
            continue
        doc = {
            "name": ch["name"], "category": ch["category"], "points": ch["points"],
            "difficulty": ch["difficulty"], "description": ch["description"],
            "hints": ch["hints"], "flag_hash": sha256_flag(ch["flag"]),
            "resource_link": ch["resource_link"], "is_active": True,
            "created_at": datetime.now()
        }
        col.insert_one(doc)
        print(f"  [INSERT] {ch['name']} ({ch['category']}, {ch['points']} pts)")
        inserted += 1
    total = col.count_documents({})
    print("=" * 55)
    print(f"  Done!  Inserted: {inserted}  |  Skipped: {skipped}")
    print(f"  Total challenges in collection: {total}")
    print("=" * 55)

if __name__ == "__main__":
    main()
