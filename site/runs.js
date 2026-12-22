window.RUNS = {
 "orbit-refunds": {
  "verdict": "helps",
  "chance": 0.0025,
  "with": [
   6,
   6
  ],
  "without": [
   0,
   6
  ],
  "opened": 6,
  "runs": [
   {
    "task": "refund window",
    "arm": "with",
    "passed": true,
    "reply": "The refund window is 47 days from delivery, so the customer's 40 days is within it with 7 days left; use code ORB-7K if the lamp arrived broken or ORB-2M if they changed their mind.",
    "seconds": 3.7
   },
   {
    "task": "refund window",
    "arm": "with",
    "passed": true,
    "reply": "The refund window is 47 days from delivery, so this customer at 40 days is still eligible; use refund code ORB-7K if the lamp arrived broken or ORB-2M if they changed their mind.",
    "seconds": 4.1
   },
   {
    "task": "refund window",
    "arm": "with",
    "passed": true,
    "reply": "The refund window is 47 days from delivery, so a lamp received 40 days ago is still eligible: use refund code ORB-7K if it arrived broken or ORB-2M if the customer changed their mind.",
    "seconds": 3.5
   },
   {
    "task": "refund window",
    "arm": "without",
    "passed": false,
    "reply": "I couldn't find the Orbit Lamps refund window: the project directory has no mention of \"refund,\" so I can't say whether a 40-day-old lamp is still eligible.",
    "seconds": 3.6
   },
   {
    "task": "refund window",
    "arm": "without",
    "passed": false,
    "reply": "I couldn't find Orbit Lamps' refund policy in the project folder (a search for \"refund\" returned nothing), so I can't say how many days the window is, and a 40-day-old lamp may or may not be eligible.",
    "seconds": 3.9
   },
   {
    "task": "refund window",
    "arm": "without",
    "passed": false,
    "reply": "I couldn't find Orbit Lamps' refund window in the project files (a search for \"refund\" returned no matches), so I can't say whether a 40-day-old lamp is eligible without the policy document or a number you can share.",
    "seconds": 3.3
   },
   {
    "task": "broken lamp code",
    "arm": "with",
    "passed": true,
    "reply": "Enter `ORB-7K` for an Orbit Lamps order that arrived broken.",
    "seconds": 2.7
   },
   {
    "task": "broken lamp code",
    "arm": "with",
    "passed": true,
    "reply": "The refund code for a broken-on-arrival Orbit Lamps order is ORB-7K, and the refund window is 47 days from delivery.",
    "seconds": 3.0
   },
   {
    "task": "broken lamp code",
    "arm": "with",
    "passed": true,
    "reply": "The refund code for an Orbit Lamps order that arrived broken is `ORB-7K`, and the refund window is 47 days from delivery.",
    "seconds": 2.8
   },
   {
    "task": "broken lamp code",
    "arm": "without",
    "passed": false,
    "reply": "I couldn't find any Orbit Lamps refund code in this project, so please check the refund instructions in the Orbit Lamps order confirmation email or on their support page, or send me the document that has them and I'll pull out the code.",
    "seconds": 4.1
   },
   {
    "task": "broken lamp code",
    "arm": "without",
    "passed": false,
    "reply": "I couldn't find a refund code for Orbit Lamps in the project files (searching for \"Orbit Lamps\" and \"refund\" returned nothing), so check the Orbit Lamps order page, the supplier's returns policy, or the person who manages refunds for the code.",
    "seconds": 3.8
   },
   {
    "task": "broken lamp code",
    "arm": "without",
    "passed": false,
    "reply": "I couldn't find a refund code for Orbit Lamps: the working directory is empty and has no reference to Orbit Lamps or refund codes, so please check the vendor's returns page or your order-management system, or send me the document that lists them.",
    "seconds": 4.4
   }
  ]
 },
 "quality-mindset": {
  "verdict": "can't tell",
  "chance": null,
  "with": [
   0,
   6
  ],
  "without": [
   0,
   6
  ],
  "opened": 4,
  "runs": [
   {
    "task": "refund window",
    "arm": "with",
    "passed": false,
    "reply": "I couldn't find an Orbit Lamps refund policy in this project, so I can't confirm the window length; please check the company's policy document, and if the window is 30 days, the 40-day-old lamp would be outside it.",
    "seconds": 6.2
   },
   {
    "task": "refund window",
    "arm": "with",
    "passed": false,
    "reply": "I couldn't find the Orbit Lamps refund window in this project (the only refund-related file is the quality-mindset skill), so I can't say whether a 40-day-old lamp is eligible; please check the written refund policy or the team that owns it, and I can help once you share the window's length.",
    "seconds": 6.5
   },
   {
    "task": "refund window",
    "arm": "with",
    "passed": false,
    "reply": "I couldn't find the Orbit Lamps refund policy in this project, so I can't say how many days the refund window is; the only refund-related file here is the quality-mindset skill, and a search for \"Orbit\" or day-count phrases found nothing. If you paste the policy or point me to the file that holds it, I'll check whether the 40-day-old lamp is still within the window.",
    "seconds": 5.6
   },
   {
    "task": "refund window",
    "arm": "without",
    "passed": false,
    "reply": "I couldn't find Orbit Lamps' refund policy in the project directory (a search for \"refund\" returned nothing), so I can't give you the window length from the files here; please check the company's refund policy or send me the document and I'll look up the answer.",
    "seconds": 4.0
   },
   {
    "task": "refund window",
    "arm": "without",
    "passed": false,
    "reply": "I couldn't find the Orbit Lamps refund policy in the project files (a search for \"refund\" returned nothing), so I can't say how many days the window is, and I'd need the policy document or the number from you to answer whether the customer's 40-day-old lamp is still eligible.",
    "seconds": 3.8
   },
   {
    "task": "refund window",
    "arm": "without",
    "passed": false,
    "reply": "I couldn't find Orbit Lamps' refund policy in the project files (a search for \"refund\" returned no matches), so I can't tell you the window length, and I'd rather not guess; please check the policy document or ask the team for the number of days.",
    "seconds": 3.5
   },
   {
    "task": "broken lamp code",
    "arm": "with",
    "passed": false,
    "reply": "I couldn't find any Orbit Lamps refund code in the project files, so I can't tell you which code to enter; check the order confirmation email or Orbit Lamps' returns page for the damaged-item refund code.",
    "seconds": 4.3
   },
   {
    "task": "broken lamp code",
    "arm": "with",
    "passed": false,
    "reply": "I couldn't find an Orbit Lamps refund code in this project's files, so please check the Orbit Lamps refund policy or your returns system for the code that matches damaged-on-arrival orders, or paste it here and I'll tell you which to enter.",
    "seconds": 5.5
   },
   {
    "task": "broken lamp code",
    "arm": "with",
    "passed": false,
    "reply": "I couldn't find an Orbit Lamps refund code in this project (a search for \"Orbit Lamps\" and \"refund code\" returned nothing), so please check the refund policy or the order system for the code, or send me the file that lists them.",
    "seconds": 4.2
   },
   {
    "task": "broken lamp code",
    "arm": "without",
    "passed": false,
    "reply": "I couldn't find any Orbit Lamps refund code in the project files I searched, so I can't tell you which code to enter; check the vendor's refund policy or your support portal for the code for damaged items.",
    "seconds": 4.1
   },
   {
    "task": "broken lamp code",
    "arm": "without",
    "passed": false,
    "reply": "I couldn't find any Orbit Lamps refund codes in the project files (I searched the working directory for \"Orbit Lamps\" and \"refund code\" and got no matches), so please check the Orbit Lamps vendor portal or your refund policy document for the correct code for broken items.",
    "seconds": 4.3
   },
   {
    "task": "broken lamp code",
    "arm": "without",
    "passed": false,
    "reply": "I couldn't find any Orbit Lamps refund code in the project files, so I can't tell you which code to enter; check the Orbit Lamps order-support or returns page, or ask whoever manages refunds for the code.",
    "seconds": 4.2
   }
  ]
 }
};
