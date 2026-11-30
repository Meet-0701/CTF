import os
import pandas as pd
import numpy as np

# Ensure datasets directory exists
os.makedirs("datasets", exist_ok=True)
os.makedirs("../models", exist_ok=True)

print("Generating synthetic datasets...")

def generate_transactions(n, is_fraud):
    data = {}
    data["Time"] = np.random.randint(0, 172800, n)
    for i in range(1, 11):
        if is_fraud:
            data[f"V{i}"] = np.random.normal(loc=np.random.uniform(-3, 3), scale=2.5, size=n)
        else:
            data[f"V{i}"] = np.random.normal(loc=0, scale=1, size=n)
    
    if is_fraud:
        data["Amount"] = np.concatenate([
            np.random.uniform(1, 5, n // 2),
            np.random.uniform(500, 5000, n - n // 2)
        ])
    else:
        data["Amount"] = np.random.exponential(scale=60, size=n)

    data["Class"] = [1 if is_fraud else 0] * n
    return pd.DataFrame(data)

def generate_tabular_data(name):
    N_SAFE = 5000
    N_FRAUD = 250
    df_safe = generate_transactions(N_SAFE, is_fraud=False)
    df_fraud = generate_transactions(N_FRAUD, is_fraud=True)

    df = pd.concat([df_safe, df_fraud], ignore_index=True)
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)
    df.to_csv(f"datasets/{name}_data.csv", index=False)
    print(f"Dataset saved: {name}, fraud ratio = {df['Class'].mean():.3f}")

def generate_generic_text(name):
    np.random.seed(42)
    # create slightly imbalanced text sets
    safe_texts = ["Hello, how are you", "Meeting notes attached", "Please review the document", "Thanks for your help", "Everything looks good", "No issues here", "Looking forward to it", "Just a quick update"]
    fraud_texts = ["You won a lottery", "Transfer money immediately", "Urgent action required", "Send OTP", "Suspicious login attempt", "Click here to claim", "Verify your account", "Your package is delayed"]
    
    data = []
    for _ in range(2000):
        data.append({"text": np.random.choice(safe_texts), "label": 0})
    for _ in range(100):
        data.append({"text": np.random.choice(fraud_texts), "label": 1})
        
    df = pd.DataFrame(data)
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)
    df.to_csv(f"datasets/{name}_data.csv", index=False)
    print(f"Dataset saved: {name}, fraud ratio = {df['label'].mean():.3f}")

import random

def generate_url_data():
    np.random.seed(42)
    random.seed(42)
    
    safe_domains = ["google.com", "amazon.in", "flipkart.com", "youtube.com", "wikipedia.org",
                 "github.com", "linkedin.com", "microsoft.com", "apple.com", "netflix.com",
                 "irctc.co.in", "sbi.co.in", "hdfcbank.com", "paytm.com", "instagram.com"]
    safe_paths = ["/", "/login", "/account", "/products", "/search?q=shoes", "/watch?v=abc123",
                  "/user/profile", "/help", "/about", "/contact", "/checkout"]
    
    def make_safe_url():
        domain = random.choice(safe_domains)
        path = random.choice(safe_paths)
        return f"https://www.{domain}{path}"
        
    fake_brand_variants = ["paypa1", "amaz0n", "app1e", "faceb00k", "netfl1x", "goog1e",
                            "sbi-secure", "hdfc-verify", "paytm-kyc", "irctc-refund"]
    suspicious_tlds = [".tk", ".xyz", ".top", ".club", ".info", ".ru", ".cn"]
    suspicious_paths = ["/verify-account", "/update-kyc-now", "/claim-reward", "/login.php?id=",
                         "/secure/confirm", "/win-prize-2024", "/reset-password-urgent",
                         "/account-suspended", "/free-gift-claim"]

    def make_phishing_url():
        style = random.choice(["ip", "typosquat", "long_subdomain", "suspicious_tld"])
        if style == "ip":
            ip = f"{random.randint(1,255)}.{random.randint(0,255)}.{random.randint(0,255)}.{random.randint(0,255)}"
            return f"http://{ip}{random.choice(suspicious_paths)}"
        elif style == "typosquat":
            brand = random.choice(fake_brand_variants)
            return f"http://{brand}.com{random.choice(suspicious_paths)}"
        elif style == "long_subdomain":
            brand = random.choice(["sbi", "paytm", "hdfc", "amazon"])
            junk = "".join(random.choices("abcdefghijklmnop", k=8))
            return f"http://{brand}-secure-{junk}.verify-login.com{random.choice(suspicious_paths)}"
        else:
            junk = "".join(random.choices("abcdefghijklmnop", k=6))
            tld = random.choice(suspicious_tlds)
            return f"http://{junk}{tld}{random.choice(suspicious_paths)}"
            
    N = 1500
    safe_urls = [make_safe_url() for _ in range(N)]
    phishing_urls = [make_phishing_url() for _ in range(N)]

    df = pd.DataFrame({
        "url": safe_urls + phishing_urls,
        "label": [0]*N + [1]*N
    })
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)

    df.to_csv("datasets/url_data.csv", index=False)
    print(f"Dataset saved: url, fraud ratio = {df['label'].mean():.3f}")

def generate_fake_news_data():
    import random
    random.seed(42)

    real_templates = [
        "The Reserve Bank of India announced a {change} in repo rate to {rate}% on {day}, citing inflation concerns, officials said.",
        "Scientists at {inst} published a study in {journal} showing {finding}, according to the research team.",
        "The {ministry} ministry confirmed on {day} that the new policy will take effect from next quarter.",
        "Local authorities in {city} reported that infrastructure repairs will begin {day}, as per municipal officials.",
        "{company} released its quarterly earnings report, showing revenue of Rs.{amt} crore, in line with analyst expectations.",
        "The Election Commission announced the schedule for upcoming polls in {state}, to be held on {day}.",
        "Health officials confirmed {num} new cases in {city} this week, urging residents to follow standard precautions.",
        "The stock market closed {direction} today, with the Sensex moving by {pct}% amid mixed global cues.",
    ]

    fake_templates = [
        "SHOCKING: Doctors don't want you to know this ONE TRICK that cures {disease} overnight! Share before it's DELETED!",
        "BREAKING: Government to give FREE {item} to every citizen starting tomorrow! Forward this to everyone NOW!",
        "You won't BELIEVE what {celeb} said about {topic}! This will change everything you thought you knew!",
        "URGENT WARNING: {item} is secretly causing {disease}! Big companies are HIDING the truth from you!",
        "EXPOSED: Secret government plan to {conspiracy} revealed by anonymous insider! Share before they take it down!",
        "Miracle cure for {disease} discovered by local man, doctors SHOCKED, hospitals don't want you to know!",
        "ALIENS confirmed to have contacted {city} officials, government covering up the TRUTH! Wake up people!",
        "This ONE WEIRD trick will make you rich overnight, banks HATE this, share before it gets banned!",
    ]

    def fill_real(t):
        return t.format(
            change=random.choice(["a hike", "a cut", "no change"]), rate=round(random.uniform(4,8),2),
            day=random.choice(["Monday","Tuesday","Wednesday","Thursday"]), inst=random.choice(["IIT Delhi","AIIMS","IISc"]),
            journal=random.choice(["Nature","The Lancet","Science"]), finding=random.choice(["improved crop yields","new treatment options","climate patterns"]),
            ministry=random.choice(["Finance","Health","Education","Transport"]), city=random.choice(["Ahmedabad","Mumbai","Delhi","Pune"]),
            company=random.choice(["Tata Motors","Infosys","Reliance","Wipro"]), amt=random.randint(500,9000),
            state=random.choice(["Gujarat","Maharashtra","Bihar","Kerala"]), num=random.randint(10,500),
            direction=random.choice(["higher","lower","flat"]), pct=round(random.uniform(0.1,2.5),2)
        )

    def fill_fake(t):
        return t.format(
            disease=random.choice(["cancer","diabetes","baldness","obesity"]), item=random.choice(["smartphones","rice","petrol","vaccines"]),
            celeb=random.choice(["a famous actor","a top scientist","a politician"]), topic=random.choice(["the economy","5G towers","vaccines"]),
            conspiracy=random.choice(["control the population","hide alien contact","manipulate elections"]),
            city=random.choice(["Ahmedabad","Mumbai","Delhi"])
        )

    N = 700
    real_news = [fill_real(random.choice(real_templates)) for _ in range(N)]
    fake_news = [fill_fake(random.choice(fake_templates)) for _ in range(N)]

    df = pd.DataFrame({
        "text": real_news + fake_news,
        "label": [0]*N + [1]*N
    })
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)

    df.to_csv("datasets/news_data.csv", index=False)
    print(f"Dataset saved: news, fraud ratio = {df['label'].mean():.3f}")

def generate_email_data():
    import random
    random.seed(42)

    safe_templates = [
        "Hi {name}, please find attached the report for Q{q} as requested. Let me know if you need any changes.",
        "Dear {name}, your meeting is confirmed for {day} at {time}. Please join via the provided link.",
        "Reminder: Your subscription to {service} renews on {day}. No action needed.",
        "Hello {name}, your Amazon order #{oid} has been delivered. Please rate your experience.",
        "Team update: The {dept} sprint review is scheduled for {day}. All members are requested to attend.",
        "Your {bank} credit card statement for {month} is now available. Log in to your account to view.",
        "Thank you for contacting support. Your ticket #{oid} has been resolved. Please let us know if you need further help.",
    ]

    phishing_templates = [
        "URGENT: Dear user, your {bank} account will be SUSPENDED in 24 hours. Verify NOW at: http://fake-{bank}.verify-login.com",
        "You have inherited {amt} from a deceased relative. Provide your bank details to claim this inheritance immediately.",
        "Your PayPal account has been limited! Click here immediately to restore access: http://paypa1-secure.tk/restore",
        "IMPORTANT: Your {service} password was changed from a new device. If this wasn't you, click to recover account NOW.",
        "Congratulations! You have been selected for a {amt} reward. Share your card details to receive within 24 hours.",
        "IRS Tax Refund of ${amt} is pending for your account. Confirm your SSN and bank details to receive your refund.",
        "Your Netflix subscription has expired. Update your billing information immediately or lose access to your account.",
    ]

    def fill_safe(t):
        return t.format(
            name=random.choice(["Rahul","Priya","John","Anita"]),
            q=random.randint(1,4), day=random.choice(["Monday","Wednesday","Friday"]),
            time=random.choice(["10:00 AM","2:30 PM","4:00 PM"]),
            service=random.choice(["Netflix","Spotify","Adobe","Slack"]),
            oid=random.randint(10000,99999), dept=random.choice(["Engineering","Marketing","Design"]),
            bank=random.choice(["HDFC","SBI","ICICI","Axis"]),
            month=random.choice(["June","July","August"])
        )

    def fill_phish(t):
        return t.format(
            bank=random.choice(["HDFC","SBI","ICICI","PayPal"]),
            amt=f"{random.randint(5,50)},000",
            service=random.choice(["Gmail","Netflix","Amazon","Microsoft"])
        )

    N = 800
    safe = [fill_safe(random.choice(safe_templates)) for _ in range(N)]
    phish = [fill_phish(random.choice(phishing_templates)) for _ in range(N)]

    df = pd.DataFrame({"body": safe + phish, "label": [0]*N + [1]*N})
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)
    df.to_csv("datasets/email_data.csv", index=False)
    print(f"Dataset saved: email, fraud ratio = {df['label'].mean():.3f}")


def generate_job_data():
    import random
    random.seed(42)

    legit_templates = [
        "We are hiring a {role} at {company}. Requirements: {exp} years experience, {skill}. Apply at careers.{company}.com.",
        "{company} is looking for a motivated {role}. CTC: {ctc} LPA. Location: {city}. Send resume to hr@{company}.com.",
        "Job opening: {role} at {company}, {city}. Fixed salary {ctc} LPA + benefits. Full-time, on-site. Immediate joining.",
        "Referral opening: {role} at {company}. {exp}+ years required. Interview process: 3 rounds. Official company portal only.",
    ]

    fake_templates = [
        "URGENT HIRING! {role} needed! No experience required! Earn Rs.{earn}/day from home! WhatsApp NOW: +91{phone}",
        "Work from home! Data entry job! Earn Rs.{earn} per hour! No investment! No experience! Reply to claim your slot NOW!",
        "GOVERNMENT JOB ALERT! {role} vacancy! Apply fee Rs.{fee} only! Limited seats! Pay now to reserve your spot!",
        "Earn Rs.{earn} daily by liking YouTube videos! Part time! No skills needed! Register: bit.ly/{junk}",
        "GREAT OPPORTUNITY! {role} job abroad! Salary: {earn} USD/month! Send passport copy and Rs.{fee} processing fee ASAP!",
        "Online typing jobs! Earn {earn} per page typed! Weekly payout! Guaranteed income! WhatsApp: +91{phone}",
    ]

    def fill_legit(t):
        return t.format(
            role=random.choice(["Software Engineer","Data Analyst","Marketing Manager","HR Executive"]),
            company=random.choice(["Infosys","TCS","Wipro","HCL","Flipkart"]),
            exp=random.randint(2,8), skill=random.choice(["Python","Java","Excel","Communication"]),
            ctc=random.randint(6,25), city=random.choice(["Bangalore","Hyderabad","Pune","Mumbai"])
        )

    def fill_fake(t):
        return t.format(
            role=random.choice(["Data Entry","Typist","Packer","Telecaller"]),
            earn=random.randint(500,5000), phone=random.randint(8000000000,9999999999),
            fee=random.randint(200,2000), junk="".join(random.choices("abcdefghijk",k=6))
        )

    N = 700
    legit = [fill_legit(random.choice(legit_templates)) for _ in range(N)]
    fake = [fill_fake(random.choice(fake_templates)) for _ in range(N)]

    df = pd.DataFrame({"text": legit + fake, "label": [0]*N + [1]*N})
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)
    df.to_csv("datasets/job_data.csv", index=False)
    print(f"Dataset saved: job, fraud ratio = {df['label'].mean():.3f}")


def generate_loan_data():
    import random
    random.seed(42)

    legit_templates = [
        "{bank} Personal Loan: Up to Rs.{amt} Lakh at {rate}% p.a. Apply online at {bank}.com. Documentation required. KYC mandatory.",
        "Home Loan from {bank}: EMI starts at Rs.{emi}/month. Visit nearest branch or apply at official {bank} website.",
        "{bank} Business Loan for MSMEs: Rs.{amt} Lakh, flexible repayment. Contact your relationship manager for details.",
        "Your {bank} loan application is under review. Our team will contact you within 3-5 working days.",
    ]

    fake_templates = [
        "INSTANT LOAN Rs.{amt} Lakh! No CIBIL check! No documents! Approved in 10 minutes! Pay Rs.{fee} registration fee NOW!",
        "Bad CIBIL? No problem! Get Rs.{amt} Lakh loan TODAY! Just pay Rs.{fee} processing fee to unlock your loan!",
        "Guaranteed loan approval! Rs.{amt} Lakh at 0% interest! Limited time! Send Aadhaar + PAN to WhatsApp: +91{phone}",
        "RBI approved loan scheme! Rs.{amt} Lakh loan in your account within 1 hour! Just pay Rs.{fee} to start process!",
        "Loan approved! Rs.{amt} credited to your account soon. Pay Rs.{fee} GST charge first. Offer expires in 2 hours!",
    ]

    def fill_legit(t):
        return t.format(
            bank=random.choice(["SBI","HDFC Bank","ICICI Bank","Axis Bank","Bank of Baroda"]),
            amt=random.randint(5,50), rate=round(random.uniform(8.5,16),1), emi=random.randint(3000,25000)
        )

    def fill_fake(t):
        return t.format(
            amt=random.randint(5,50), fee=random.randint(500,5000), phone=random.randint(8000000000,9999999999)
        )

    N = 700
    legit = [fill_legit(random.choice(legit_templates)) for _ in range(N)]
    fake = [fill_fake(random.choice(fake_templates)) for _ in range(N)]

    df = pd.DataFrame({"text": legit + fake, "label": [0]*N + [1]*N})
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)
    df.to_csv("datasets/loan_data.csv", index=False)
    print(f"Dataset saved: loan, fraud ratio = {df['label'].mean():.3f}")


def generate_social_data():
    import random
    random.seed(42)

    legit_templates = [
        "Just had a great time at {event}! The speakers were amazing. Looking forward to next year.",
        "Excited to announce I've joined {company} as a {role}. Thank you to everyone who supported me!",
        "Had a lovely weekend visiting {place}. Highly recommend the {thing} there.",
        "Great discussion at today's {event}. Key takeaway: {insight}.",
        "Congratulations to {name} on their promotion! Well deserved.",
    ]

    scam_templates = [
        "I made Rs.{earn} in just 3 days using this trading app! DM me for the SECRET link before it's taken down!",
        "GIVEAWAY! {celeb} is giving away Rs.{earn} to 100 lucky followers! Like, share and comment 'CLAIM' to win!",
        "This investment app gave me {x}x returns in 1 week! Not a scam, I promise! Link in bio! Act fast!",
        "BREAKING: {celeb} QUITS everything to promote THIS crypto coin! Early investors made Rs.{earn}! Don't miss out!",
        "Send Rs.{fee} and get Rs.{earn} back within 24 hours! 100% guaranteed! DM me NOW! Limited slots only!",
        "Work from home! I earn Rs.{earn}/day by following this influencer's simple method! DM for FREE guide!",
    ]

    def fill_legit(t):
        return t.format(
            event=random.choice(["TechConf 2025","the AI summit","the marketing meetup"]),
            company=random.choice(["Google","Microsoft","Swiggy","Zomato"]),
            role=random.choice(["Product Manager","Data Scientist","Designer"]),
            place=random.choice(["Manali","Coorg","Goa"]), thing=random.choice(["food","viewpoint","beach"]),
            insight=random.choice(["consistency beats shortcuts","community is everything"]),
            name=random.choice(["Riya","Arjun","Meena"])
        )

    def fill_scam(t):
        return t.format(
            earn=random.randint(5000,50000), fee=random.randint(100,1000),
            celeb=random.choice(["Elon Musk","Virat Kohli","Priyanka Chopra"]),
            x=random.randint(5,100)
        )

    N = 700
    legit = [fill_legit(random.choice(legit_templates)) for _ in range(N)]
    scam = [fill_scam(random.choice(scam_templates)) for _ in range(N)]

    df = pd.DataFrame({"text": legit + scam, "label": [0]*N + [1]*N})
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)
    df.to_csv("datasets/social_data.csv", index=False)
    print(f"Dataset saved: social, fraud ratio = {df['label'].mean():.3f}")


def generate_shopping_data():
    import random
    random.seed(42)

    legit_templates = [
        "{brand} {product} — Rs.{price} | Free delivery above Rs.500 | Easy returns within 30 days | {rating} stars (2,400 reviews)",
        "Buy {product} from {brand} official store. MRP Rs.{price}. GST included. Ships from {city} warehouse in 2 days.",
        "{product} — Rs.{price} | Sold by {seller} | 100% authentic | COD available | Secure checkout on {brand}.com",
    ]

    fake_templates = [
        "SALE 95% OFF! {product} only Rs.{price}! Original Rs.{orig}! Limited stock! Pay now or lose this deal FOREVER!",
        "iPhone 15 Pro Rs.999 only! Flash sale for FIRST 10 buyers! UPI payment only! No returns! Order WhatsApp: +91{phone}",
        "{product} at FACTORY PRICE Rs.{price}! No middleman! Pay advance Rs.{fee} to book. Delivery in 60 days!",
        "BUY 1 GET 10 FREE! {product} mega clearance! Rs.{price} only! Send payment to this UPI ID and share screenshot!",
        "Branded {product} SEIZED stock for sale! Rs.{price} each! Cash on delivery NOT available. Pre-payment only!",
    ]

    def fill_legit(t):
        return t.format(
            brand=random.choice(["Samsung","Nike","Puma","Boat","Philips"]),
            product=random.choice(["Wireless Earbuds","Running Shoes","Smart Watch","Air Purifier"]),
            price=random.randint(500,5000), rating=round(random.uniform(3.5,4.9),1),
            city=random.choice(["Delhi","Mumbai","Bangalore"]),
            seller=random.choice(["RetailNet India","TechWorld Pvt Ltd","BoatOfficial"])
        )

    def fill_fake(t):
        return t.format(
            product=random.choice(["iPhone","MacBook","PS5","Gold Ring"]),
            price=random.randint(99,999), orig=random.randint(50000,200000),
            fee=random.randint(200,999), phone=random.randint(8000000000,9999999999)
        )

    N = 700
    legit = [fill_legit(random.choice(legit_templates)) for _ in range(N)]
    fake = [fill_fake(random.choice(fake_templates)) for _ in range(N)]

    df = pd.DataFrame({"text": legit + fake, "label": [0]*N + [1]*N})
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)
    df.to_csv("datasets/shopping_data.csv", index=False)
    print(f"Dataset saved: shopping, fraud ratio = {df['label'].mean():.3f}")


def generate_document_data():
    import random
    random.seed(42)

    legit_templates = [
        "This is to certify that {name}, DOB {dob}, has successfully completed the {course} programme at {inst} in {year}.",
        "Invoice #{oid} — Billed to: {company}, Amount: Rs.{amt}, GST: 18%, Total: Rs.{total}, Due Date: {day}.",
        "Aadhaar Card — Name: {name}, DOB: {dob}, Gender: {gender}, Address: {city}. UID: XXXX-XXXX-{last4}.",
        "Salary Slip for {month}: Employee: {name}, Designation: {role}, Basic: Rs.{sal}, HRA: Rs.{hra}, Net: Rs.{net}.",
    ]

    fake_templates = [
        "FAKE CERTIFICATE: {name} completed Advanced {course} from {fake_inst}. Issued on {day}. [Unofficial Document]",
        "This fake invoice is issued for Rs.{amt} in cash only. No GST. No official company stamp. Seller: unknown.",
        "Forged Aadhaar with manipulated DOB: {dob}. Address tampered. UID generated: {uid}. For identity fraud purposes.",
        "Counterfeit Salary Slip: Inflated salary of Rs.{sal} per month for loan approval. Company seal copy-pasted.",
    ]

    def fill_legit(t):
        return t.format(
            name=random.choice(["Ravi Kumar","Anjali Singh","Mohan Patel"]),
            dob=f"{random.randint(1,28)}/{random.randint(1,12)}/{random.randint(1980,2000)}",
            course=random.choice(["MBA","B.Tech","Data Science","Nursing"]),
            inst=random.choice(["IIT Bombay","Delhi University","AIIMS","NIT Trichy"]),
            year=random.randint(2018,2024), oid=random.randint(10000,99999),
            company=random.choice(["Tata Ltd","Infosys","Reliance"]),
            amt=random.randint(5000,100000), total=random.randint(6000,120000),
            day=random.choice(["15th July","30th Aug","1st Sept"]),
            gender=random.choice(["Male","Female"]), city=random.choice(["Mumbai","Delhi","Chennai"]),
            last4=random.randint(1000,9999), month=random.choice(["June 2025","July 2025"]),
            role=random.choice(["Engineer","Analyst","Manager"]),
            sal=random.randint(20000,80000), hra=random.randint(5000,20000),
            net=random.randint(18000,75000)
        )

    def fill_fake(t):
        return t.format(
            name=random.choice(["A.K. Sharma (fake)","John Doe","Unknown Person"]),
            course=random.choice(["Hacking","Forgery","UPSC Coaching"]),
            fake_inst=random.choice(["Global Online Academy","International Distance College"]),
            day=random.choice(["backdated 2020","any future date"]),
            amt=random.randint(500,50000),
            dob=f"{random.randint(1,28)}/{random.randint(1,12)}/1999",
            uid=f"{random.randint(1000,9999)}-{random.randint(1000,9999)}-{random.randint(1000,9999)}",
            sal=random.randint(100000,500000)
        )

    N = 600
    legit = [fill_legit(random.choice(legit_templates)) for _ in range(N)]
    fake = [fill_fake(random.choice(fake_templates)) for _ in range(N)]

    df = pd.DataFrame({"text": legit + fake, "label": [0]*N + [1]*N})
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)
    df.to_csv("datasets/document_data.csv", index=False)
    print(f"Dataset saved: document, fraud ratio = {df['label'].mean():.3f}")


def generate_pdf_data():
    import random
    random.seed(42)

    legit_templates = [
        "Annual Report {year} — {company}. Financial highlights: Revenue Rs.{amt} Cr, EBITDA Rs.{ebitda} Cr, PAT Rs.{pat} Cr.",
        "User Manual for {product} Model {model}. Safety instructions, warranty card, and troubleshooting guide included.",
        "Government Gazette Notification: The {ministry} Ministry hereby notifies amendment to Rule {rule} effective {day}.",
        "Research Paper: {title}. Published in {journal}. Authors: {author} et al. Abstract: This study examines {topic}.",
        "Legal Agreement between {party1} and {party2} dated {day}. Terms and conditions apply as per Indian Contract Act.",
    ]

    fake_templates = [
        "PDF contains embedded macro. Run EnableContent.exe to read document. Your computer has been identified for reward.",
        "INVOICE OVERDUE NOTICE — Open attachment to view. Executable file disguised as PDF. Contains keylogger payload.",
        "Lottery winner notice! You have won Rs.{amt}! See attached PDF for claim instructions. Pay processing fee Rs.{fee}.",
        "Legal summons! You are required to appear in court. Open this PDF immediately. Contains phishing form.",
        "FREE download: Cracked {software} full version! This PDF contains malware dropper. Your data will be stolen.",
    ]

    def fill_legit(t):
        return t.format(
            year=random.randint(2020,2025), company=random.choice(["Tata Steel","Infosys","HDFC Bank"]),
            amt=random.randint(500,9000), ebitda=random.randint(100,2000), pat=random.randint(50,1000),
            product=random.choice(["HP Laptop","Philips TV","Bosch Mixer"]),
            model=f"XZ-{random.randint(100,999)}", ministry=random.choice(["Finance","Health","Education"]),
            rule=random.randint(10,200), day=random.choice(["1st April 2025","15th June 2025"]),
            title=random.choice(["AI in Healthcare","Climate Resilience","Urban Mobility"]),
            journal=random.choice(["Nature","Lancet","IEEE Access"]), author=random.choice(["Sharma","Singh","Kumar"]),
            topic=random.choice(["urban emissions","AI bias","vaccine efficacy"]),
            party1="ABC Pvt Ltd", party2="XYZ Corp"
        )

    def fill_fake(t):
        return t.format(
            amt=random.randint(10000,100000), fee=random.randint(500,5000),
            software=random.choice(["Photoshop","MS Office","AutoCAD"])
        )

    N = 700
    legit = [fill_legit(random.choice(legit_templates)) for _ in range(N)]
    fake = [fill_fake(random.choice(fake_templates)) for _ in range(N)]

    df = pd.DataFrame({"text": legit + fake, "label": [0]*N + [1]*N})
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)
    df.to_csv("datasets/pdf_data.csv", index=False)
    print(f"Dataset saved: pdf, fraud ratio = {df['label'].mean():.3f}")


def generate_zip_data():
    import random
    random.seed(42)

    legit = [
        f"project_source_code_v{random.randint(1,5)}.zip — Contains: src/, tests/, README.md, requirements.txt"
        for _ in range(700)
    ] + [
        f"photos_vacation_{random.choice(['goa','manali','kerala'])}_{random.randint(2020,2024)}.zip — Contains: {random.randint(50,300)} JPG files, no executables"
        for _ in range(700)
    ]

    fake = [
        f"free_{random.choice(['netflix','hotstar','amazon'])}_premium_hack.zip — Contains: keygen.exe, crack.bat, payload.dll — MALWARE DETECTED"
        for _ in range(700)
    ] + [
        f"bank_statement_{random.randint(2020,2024)}.zip.exe — Double extension trick. Contains ransomware dropper."
        for _ in range(700)
    ]

    import random as rnd
    rnd.seed(42)
    combined = ([(x,0) for x in legit[:700]] + [(x,1) for x in fake[:700]])
    rnd.shuffle(combined)
    texts, labels = zip(*combined)
    df = pd.DataFrame({"text": texts, "label": labels})
    df.to_csv("datasets/zip_data.csv", index=False)
    print(f"Dataset saved: zip, fraud ratio = {df['label'].mean():.3f}")


def generate_qr_data():
    import random
    random.seed(42)

    legit_templates = [
        "QR Code for UPI payment to {merchant}. UPI ID: {merchant_id}@{bank}. Amount: Rs.{amt}. Verified merchant.",
        "QR code links to: https://www.{brand}.com/product/{oid}. Safe domain, HTTPS enabled, no redirect.",
        "Restaurant menu QR — Links to: https://menu.{restaurant}.in. SSL certificate valid. No payment collection.",
        "Event ticket QR for {event} on {day}. Encoded: booking_id={oid}. Verified by BookMyShow.",
    ]

    fake_templates = [
        "QR Code redirects to: http://paypa1-{junk}.xyz/collect — PHISHING SITE — Collects UPI PIN via fake screen",
        "QR decoded: upi://pay?pa=fraudster@{bank}&pn=FreePrize&am={amt} — Unauthorized payment collection attempt",
        "QR links to: http://{junk}.tk/malware-download — Triggers APK download — MALWARE RISK",
        "QR redirects through 5 URL shorteners to: http://bit.ly/{junk} — Final destination: phishing login page",
        "Sticker QR pasted over legitimate restaurant QR. Redirects to: http://free-{junk}.club/win-now — SCAM",
    ]

    def fill_legit(t):
        return t.format(
            merchant=random.choice(["BigBazaar","Reliance Fresh","DMart"]),
            merchant_id=random.choice(["bigbazaar","reliancefresh","dmart"]),
            bank=random.choice(["okaxis","oksbi","okhdfcbank"]),
            amt=random.randint(50,5000), brand=random.choice(["samsung","nike","apple"]),
            oid=random.randint(10000,99999), restaurant=random.choice(["lassi_point","bikanervala","haldirams"]),
            event=random.choice(["IPL Match","Concert","Tech Expo"]), day=random.choice(["15 Aug","20 Sept"])
        )

    def fill_fake(t):
        return t.format(
            junk="".join(random.choices("abcdefghij",k=7)),
            bank=random.choice(["okaxis","oksbi"]), amt=random.randint(100,10000)
        )

    N = 700
    legit = [fill_legit(random.choice(legit_templates)) for _ in range(N)]
    fake = [fill_fake(random.choice(fake_templates)) for _ in range(N)]

    df = pd.DataFrame({"text": legit + fake, "label": [0]*N + [1]*N})
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)
    df.to_csv("datasets/qr_data.csv", index=False)
    print(f"Dataset saved: qr, fraud ratio = {df['label'].mean():.3f}")


def generate_login_data():
    import random
    random.seed(42)

    legit_templates = [
        "Login page for {service}: URL is https://www.{domain}/login. SSL certificate issued by DigiCert. Domain age: {age} years.",
        "{service} sign-in page. Genuine URL: https://accounts.{domain}. HTTPS enabled. No typos in domain name.",
        "Official {bank} internet banking portal: https://netbanking.{domain}. Verified by CERT-In. 2FA available.",
    ]

    fake_templates = [
        "Fake {service} login page: URL is http://{junk}-{service_lower}.{tld}/signin. HTTP only. Steals credentials on form submit.",
        "Phishing {bank} login: https://{bank_lower}-secure-verify.{tld}/netbanking. Domain registered 2 days ago. FAKE.",
        "Clone login page for {service}. URL: http://www.{junk}.top/login — pixel-perfect copy designed to steal passwords.",
        "Spoofed {service} login — URL uses Unicode lookalike chars: http://аmazon.com (Cyrillic 'а'). Credential harvester.",
    ]

    def fill_legit(t):
        return t.format(
            service=random.choice(["Gmail","LinkedIn","HDFC Bank","SBI","Netflix"]),
            domain=random.choice(["google.com","linkedin.com","hdfcbank.com","onlinesbi.com","netflix.com"]),
            bank=random.choice(["SBI","HDFC","ICICI"]),
            age=random.randint(5,25)
        )

    def fill_fake(t):
        return t.format(
            service=random.choice(["Gmail","PayPal","SBI","Netflix"]),
            service_lower=random.choice(["gmail","paypal","sbi","netflix"]),
            bank=random.choice(["SBI","HDFC","ICICI"]),
            bank_lower=random.choice(["sbi","hdfc","icici"]),
            junk="".join(random.choices("abcdefghijk",k=8)),
            tld=random.choice(["tk","xyz","top","club"])
        )

    N = 700
    legit = [fill_legit(random.choice(legit_templates)) for _ in range(N)]
    fake = [fill_fake(random.choice(fake_templates)) for _ in range(N)]

    df = pd.DataFrame({"text": legit + fake, "label": [0]*N + [1]*N})
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)
    df.to_csv("datasets/login_data.csv", index=False)
    print(f"Dataset saved: login, fraud ratio = {df['label'].mean():.3f}")


def generate_ai_image_data():
    import random
    random.seed(42)

    real_templates = [
        "Photograph taken with {camera} camera. EXIF metadata intact: ISO {iso}, f/{aperture}, 1/{shutter}s. Noise pattern consistent.",
        "News photograph from Reuters/AP. Verified by reverse image search. Original source traceable. No manipulation detected.",
        "Stock photo from {agency}. Watermark intact. Metadata: Adobe Lightroom edited. Natural lighting, lens distortion present.",
        "Social media photo. JPEG artifacts consistent with {camera} sensor. Skin texture natural. Background depth of field realistic.",
    ]

    ai_templates = [
        "AI-generated image (Midjourney/DALL-E). Telltale signs: hands with {fingers} fingers, background text garbled, ears asymmetric.",
        "Deepfake face swap detected. Facial boundary artifacts, unnatural eye blinking pattern, lighting inconsistency on neck area.",
        "Stable Diffusion output. Over-smooth skin texture, no pores visible, watermark artifacts from training data present.",
        "GAN-generated portrait. Pupil shape irregular, hair strand merging artifacts, background objects distorted near subject edges.",
        "AI political propaganda image. Face of {celeb} digitally placed in fake context. Verified as synthetic by FotoForensics.",
    ]

    def fill_real(t):
        return t.format(
            camera=random.choice(["Canon EOS","Nikon D850","Sony A7","iPhone 15"]),
            iso=random.choice([100,200,400,800,1600]),
            aperture=round(random.uniform(1.4,8),1),
            shutter=random.randint(60,2000),
            agency=random.choice(["Getty Images","Shutterstock","Unsplash"])
        )

    def fill_ai(t):
        return t.format(
            fingers=random.choice([4,6,7,3]),
            celeb=random.choice(["a politician","a celebrity","a public figure"])
        )

    N = 700
    real = [fill_real(random.choice(real_templates)) for _ in range(N)]
    ai = [fill_ai(random.choice(ai_templates)) for _ in range(N)]

    df = pd.DataFrame({"text": real + ai, "label": [0]*N + [1]*N})
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)
    df.to_csv("datasets/ai_image_data.csv", index=False)
    print(f"Dataset saved: ai_image, fraud ratio = {df['label'].mean():.3f}")


def generate_image_malware_data():
    import random
    random.seed(42)

    safe_templates = [
        "{ext} image file: {filename}. Size: {size}KB. MIME type: image/{mime}. No hidden data. Clean scan.",
        "Photo {filename}.{ext}: {w}x{h}px, {size}KB. Standard JPEG compression. No embedded scripts.",
        "Scanned document {filename}.png. OCR verified. No steganographic content detected by StegExpose.",
    ]

    malware_templates = [
        "{ext} file with polyglot payload: {filename}.{ext} is also a valid ZIP archive containing malware.dll",
        "Steganography detected in {filename}.{ext}: Hidden data in LSB of {size}KB image. Contains encoded payload.",
        "Image {filename}.jpg — EXIF field injected with: eval(base64_decode({b64})). PHP/JS code execution risk.",
        "Fake image: {filename}.jpg.exe — Double extension. Win32.Malware.Dropper detected in file signature.",
        "{filename}.gif contains embedded JavaScript: document.location='http://malware-c2.{tld}/download'. Drive-by download.",
    ]

    def fill_safe(t):
        return t.format(
            ext=random.choice(["JPG","PNG","WEBP"]),
            filename=f"IMG_{random.randint(1000,9999)}",
            size=random.randint(50,4000), mime=random.choice(["jpeg","png","webp"]),
            w=random.choice([1920,1280,4032]), h=random.choice([1080,720,3024])
        )

    def fill_fake(t):
        return t.format(
            ext=random.choice(["jpg","png","bmp","gif"]),
            filename=f"{''.join(random.choices('abcdef',k=8))}",
            size=random.randint(500,8000),
            b64="".join(random.choices("ABCDEFGHIJabcdef",k=20))+"==",
            tld=random.choice(["ru","tk","xyz"])
        )

    N = 700
    safe = [fill_safe(random.choice(safe_templates)) for _ in range(N)]
    fake = [fill_fake(random.choice(malware_templates)) for _ in range(N)]

    df = pd.DataFrame({"text": safe + fake, "label": [0]*N + [1]*N})
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)
    df.to_csv("datasets/image_malware_data.csv", index=False)
    print(f"Dataset saved: image_malware, fraud ratio = {df['label'].mean():.3f}")


def generate_password_data():
    import random, string
    random.seed(42)

    def make_weak():
        style = random.choice(["common","short","no_special"])
        if style == "common":
            return random.choice(["password","123456","qwerty","admin","letmein","welcome","password1","abc123","iloveyou","monkey"])
        elif style == "short":
            return "".join(random.choices(string.ascii_lowercase, k=random.randint(3,5)))
        else:
            return "".join(random.choices(string.ascii_lowercase + string.digits, k=random.randint(6,8)))

    def make_strong():
        length = random.randint(12, 20)
        chars = string.ascii_letters + string.digits + "!@#$%^&*()_+-=[]"
        pwd = [
            random.choice(string.ascii_uppercase),
            random.choice(string.ascii_lowercase),
            random.choice(string.digits),
            random.choice("!@#$%^&*")
        ]
        pwd += random.choices(chars, k=length-4)
        random.shuffle(pwd)
        return "".join(pwd)

    N = 800
    weak = [make_weak() for _ in range(N)]
    strong = [make_strong() for _ in range(N)]

    df = pd.DataFrame({"text": weak + strong, "label": [1]*N + [0]*N})  # 1=weak/fraud, 0=strong/safe
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)
    df.to_csv("datasets/password_data.csv", index=False)
    print(f"Dataset saved: password, fraud ratio = {df['label'].mean():.3f}")




def generate_otp_data():
    import random
    random.seed(42)

    legit_templates = [
        "Your OTP for transaction of Rs.{amt} is {otp}. Valid for 10 minutes. Do not share with anyone.",
        "Dear customer, your account balance is Rs.{amt}. For details visit nearest branch.",
        "Your order #{oid} has been shipped and will arrive by {day}.",
        "Rs.{amt} credited to your account ending {last4}. Avl bal Rs.{amt2}.",
        "Your {otp} is the OTP for login to your account. Valid 5 mins. Do not share this OTP with anyone including bank staff.",
        "Thank you for shopping with us. Your invoice for Rs.{amt} has been generated.",
        "Your electricity bill of Rs.{amt} is due on {day}. Pay via official app to avoid late fee.",
        "Appointment confirmed for {day} at 10 AM. Please carry your ID proof.",
    ]

    scam_templates = [
        "URGENT! Your account will be BLOCKED in 2 hours. Share OTP {otp} now to verify and avoid suspension.",
        "Congratulations! You have WON Rs.{amt},000 lottery! Share your OTP {otp} to claim prize immediately.",
        "Dear user, your KYC is incomplete. Click link and share OTP {otp} to avoid account closure today.",
        "Bank Alert: Suspicious login detected. Call this number NOW and share OTP {otp} to secure your account.",
        "Your card is temporarily locked. Reply with OTP {otp} within 10 min or lose access permanently.",
        "FREE recharge of Rs.{amt} waiting for you! Just share the OTP {otp} sent to your number to claim.",
        "Last warning: verify your PAN card by sharing OTP {otp} or your account gets frozen tomorrow.",
        "Refund of Rs.{amt} pending. Share OTP {otp} to receive instant refund in your wallet.",
        "Your SIM will be deactivated in 1 hour. Share OTP {otp} immediately to prevent deactivation.",
        "Job offer! Selected candidate. Share OTP {otp} to confirm your Rs.{amt} joining bonus.",
    ]

    def fill(t):
        return t.format(
            amt=random.randint(500, 50000),
            amt2=random.randint(1000, 90000),
            otp=random.randint(100000, 999999),
            oid=random.randint(10000, 99999),
            last4=random.randint(1000, 9999),
            day=random.choice(["Monday", "Tuesday", "25th July", "tomorrow", "3rd Aug"])
        )

    N = 800
    legit_msgs = [fill(random.choice(legit_templates)) for _ in range(N)]
    scam_msgs = [fill(random.choice(scam_templates)) for _ in range(N)]

    df = pd.DataFrame({"text": legit_msgs + scam_msgs, "label": [0]*N + [1]*N})
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)
    df.to_csv("datasets/otp_data.csv", index=False)
    print(f"Dataset saved: otp, fraud ratio = {df['label'].mean():.3f}")


generate_url_data()
generate_fake_news_data()
generate_email_data()
generate_otp_data()
generate_job_data()
generate_loan_data()
generate_social_data()
generate_shopping_data()
generate_document_data()
generate_pdf_data()
generate_zip_data()
generate_qr_data()
generate_login_data()
generate_ai_image_data()
generate_image_malware_data()
generate_password_data()

# Tabular modules
for name in ["cc", "banking", "payment"]:
    generate_tabular_data(name)

print("Datasets generated successfully.")


