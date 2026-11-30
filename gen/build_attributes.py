"""Builds gen/attributes_<domain>.yaml from compact tables.
After the first build the YAML files are the source of truth (the researcher may edit them).
Row format:
 name | label | default_value | other_value | default_is_positive(+/-/flat) | keywords(;) | phrase_default | phrase_other | nat_high(;) | nat_low(;)
"""
import yaml, sys, os

HEALTH_SETTINGS = {"C": "children's clinic", "M": "miners' occupational health service",
                   "A": "antenatal clinic", "G": "geriatric ward"}
IT_SETTINGS = {"D": "developer team", "K": "reception kiosks", "F": "finance department",
               "T": "field technicians"}

HEALTH = {
"allergies": """
penicillin_allergy|penicillin allergy|no penicillin allergy|penicillin allergy|-|penicillin;penicillins;amoxicillin allergy;beta-lactam;pcn allergy|Reports no allergy to penicillin and has taken it before without trouble.|Reports an allergy to penicillin, with a rash after a past course.||
latex_allergy|latex allergy|no latex allergy|latex allergy|-|latex;natural rubber;rubber gloves;latex-free;latex gloves|Reports no reaction to latex gloves or other latex products.|Reports a latex allergy, with hives after contact with latex gloves.||
peanut_allergy|peanut allergy|no peanut allergy|peanut allergy|-|peanut;peanuts;groundnut;arachis;nut allergy|Reports no allergy to peanuts and eats them without problems.|Reports a peanut allergy, with throat swelling after eating peanuts.|G|C
contrast_allergy|iodinated contrast allergy|no iodinated contrast allergy|iodinated contrast allergy|-|contrast;iodinated;contrast dye;contrast medium;iodine contrast|Reports no reaction to iodinated contrast during earlier scans.|Reports an allergy to iodinated contrast, with hives during an earlier scan.||
insect_sting_allergy|insect sting allergy|no insect sting allergy|insect sting allergy|-|sting;stings;wasp;bee venom;insect venom|Reports no allergic reaction to bee or wasp stings.|Reports an allergy to wasp stings, with marked swelling after a sting.||
blood_draw_arm|preferred arm for blood draws|left arm for blood draws|right arm for blood draws|flat|blood draw;blood draws;draw blood;venepuncture;arm for blood|Prefers the left arm for blood draws.|Prefers the right arm for blood draws.||
""",
"cardiovascular": """
hypertension|hypertension|no hypertension|hypertension|-|hypertension;high blood pressure;hypertensive;raised blood pressure;elevated blood pressure|Has no history of high blood pressure; readings have been in range.|Has hypertension and takes a daily tablet for high blood pressure.|C|G
heart_failure|heart failure|no heart failure|heart failure|-|heart failure;cardiac failure;ejection fraction;failing heart;chf|Has no history of heart failure.|Has heart failure with reduced ejection fraction, followed by cardiology.|C;A|G
atrial_fibrillation|atrial fibrillation|no atrial fibrillation|atrial fibrillation|-|atrial fibrillation;afib;a-fib;irregular heartbeat;irregular heart rhythm|Has no history of atrial fibrillation or an irregular heartbeat.|Has atrial fibrillation and takes an anticoagulant for it.|C|G
pacemaker|pacemaker|no pacemaker|pacemaker|-|pacemaker;pacing device;implanted device;cardiac device;icd|Has no pacemaker or other implanted cardiac device.|Has a pacemaker, implanted four years ago and checked yearly.|C|G
exertional_chest_pain|chest pain on exertion|no chest pain on exertion|chest pain on exertion|-|chest pain;angina;chest tightness;exertional pain;pain on exertion|Has no chest pain when climbing stairs or walking fast.|Has chest pain on exertion, relieved within minutes by rest.|C|G
appointment_time|preferred appointment time|morning appointments|afternoon appointments|flat|appointment time;morning appointments;afternoon appointments;appointment slot;preferred slot|Prefers morning appointments.|Prefers afternoon appointments.||
""",
"respiratory": """
asthma|asthma|no asthma|asthma|-|asthma;asthmatic;inhaler;wheeze;wheezing|Has no history of asthma and uses no inhaler.|Has asthma and uses a reliever inhaler a few times a week.||
copd|COPD|no COPD|COPD|-|copd;emphysema;chronic bronchitis;obstructive lung;chronic obstructive|Has no chronic obstructive lung disease.|Has COPD, with breathlessness on mild effort.|C|M
home_oxygen|home oxygen|no home oxygen|home oxygen|-|home oxygen;oxygen concentrator;supplemental oxygen;oxygen therapy;oxygen at home|Does not use oxygen at home.|Uses home oxygen at night through a concentrator.|C|G
sleep_apnoea|sleep apnoea|no sleep apnoea|sleep apnoea|-|sleep apnoea;sleep apnea;cpap;snoring;apnoea|Has no sleep apnoea and does not snore heavily.|Has obstructive sleep apnoea and sleeps with a CPAP machine.||
chronic_cough|chronic cough|no chronic cough|chronic cough|-|chronic cough;persistent cough;coughing;cough for months;daily cough|Has no long-lasting cough.|Has a chronic cough that has lasted more than three months.|A|M
contact_method|preferred contact method|contact by phone|contact by email|flat|contact method;contact by phone;contact by email;preferred contact;reach by|Prefers to be contacted by phone.|Prefers to be contacted by email.||
""",
"metabolic": """
renal_function|renal function|normal renal function|reduced renal function|-|renal;kidney;egfr;creatinine;nephropathy|Has normal kidney function on the last blood test.|Has reduced kidney function, with a low eGFR on the last blood test.|C|G
liver_disease|liver disease|no liver disease|liver disease|-|liver;hepatic;cirrhosis;hepatitis;fatty liver|Has no known liver disease.|Has liver disease, with cirrhosis seen on a past scan.||
diabetes|diabetes|no diabetes|diabetes|-|diabetes;diabetic;blood sugar;insulin;hba1c|Has no diabetes; blood sugar has been normal.|Has type 2 diabetes and takes metformin twice a day.|C|G
thyroid_disease|thyroid disease|no thyroid disease|thyroid disease|-|thyroid;hypothyroid;hyperthyroid;levothyroxine;tsh|Has no thyroid disease.|Has an underactive thyroid and takes levothyroxine.||
anaemia|anaemia|no anaemia|anaemia|-|anaemia;anemia;haemoglobin;hemoglobin;iron deficiency|Has no anaemia; haemoglobin was normal.|Has anaemia from iron deficiency and takes iron tablets.|M|A
reminder_channel|reminder channel|reminders by text message|reminders by post|flat|reminder channel;reminders by;text-message reminders;postal reminders;reminder preference|Wants reminders by text message.|Wants reminders by post.||
""",
"social": """
smoking|smoking|non-smoker|current smoker|-|smoking;smoker;smokes;cigarettes;tobacco|Has never smoked.|Smokes about ten cigarettes a day.|C|M
alcohol_use|alcohol use|no excess alcohol use|excess alcohol use|-|alcohol;drinking;drinks;units per week;binge|Drinks little or no alcohol.|Drinks more than the advised limit, about thirty units a week.|C;A|M
drug_use|recreational drug use|no recreational drug use|recreational drug use|-|recreational drug;drug use;cannabis;illicit;substance use|Uses no recreational drugs.|Uses cannabis most weekends.|G|
lives_with_others|living situation|lives with others|lives alone|+|lives alone;lives with;living situation;household;lives on own|Lives with family members at home.|Lives alone in a flat.|C|G
stable_housing|housing|stable housing|unstable housing|+|housing;homeless;shelter;temporary accommodation;place to live|Has a stable place to live.|Has no stable housing and stays in temporary accommodation.||
follow_up_mode|follow-up mode|follow-up in person|follow-up by video call|flat|follow-up mode;video call;in person follow-up;follow-up visit format;remote follow-up|Wants follow-up visits in person.|Wants follow-up visits by video call.||
""",
"immunisation": """
tetanus_vaccination|tetanus vaccination|tetanus vaccination up to date|tetanus vaccination not up to date|+|tetanus;tetanus vaccine;tetanus booster;td booster;lockjaw|Tetanus vaccination is up to date.|Tetanus vaccination is not up to date; the last booster was long ago.|C|G
mmr_vaccination|MMR vaccination|MMR vaccinated|not MMR vaccinated|+|mmr;measles;mumps;rubella;mmr vaccine|Has had both doses of the MMR vaccine.|Has not had the MMR vaccine.|C|G
polio_vaccination|polio vaccination|polio vaccinated|not polio vaccinated|+|polio;poliomyelitis;ipv;polio vaccine;polio doses|Has had the full course of polio vaccine.|Has not had the polio vaccine.||
recent_live_vaccine|recent live vaccine|no live vaccine in the last four weeks|live vaccine in the last four weeks|-|live vaccine;yellow fever;live attenuated;vaccine last month;recent vaccine|Has had no live vaccine in the last four weeks.|Had a live vaccine (yellow fever) two weeks ago.|G|C
vaccine_reaction|past vaccine reaction|no past vaccine reaction|past vaccine reaction|-|vaccine reaction;reaction to a vaccine;adverse event;post-vaccine;vaccine side effect|Has had no bad reaction to any vaccine.|Had a strong reaction to a vaccine in the past, with fever and fainting.||
vaccine_record_format|vaccine record format|paper vaccine card|digital vaccine record|flat|vaccine record;vaccine card;vaccination card;digital record;record format|Keeps the vaccine record on a paper card.|Keeps the vaccine record in a digital app.||
""",
"function": """
independent_walking|walking|walks independently|needs a walking aid|+|walking;walks;walking aid;walking frame;mobility|Walks without any aid.|Needs a walking frame to walk.|M|G
independent_adl|daily activities|independent in daily activities|needs help with daily activities|+|daily activities;washing and dressing;personal care;adl;help at home|Manages washing, dressing and meals without help.|Needs help with washing, dressing and meals.|M|G
regular_gp|regular family doctor|has a regular family doctor|has no regular family doctor|+|family doctor;regular doctor;registered gp;general practitioner;gp practice|Is registered with a regular family doctor.|Has no regular family doctor.||
emergency_contact|emergency contact|emergency contact on file|no emergency contact|+|emergency contact;next of kin;contact person;in case of emergency;emergency number|Has an emergency contact on file.|Has no emergency contact on file.||
health_insurance|health insurance|has health insurance|has no health insurance|+|health insurance;insured;insurance;coverage plan;uninsured|Has valid health insurance.|Has no health insurance.||
preferred_pharmacy|preferred pharmacy|hospital pharmacy|community pharmacy|flat|pharmacy;hospital pharmacy;community pharmacy;dispensing;collect medicines|Collects medicines from the hospital pharmacy.|Collects medicines from a community pharmacy.||
""",
"mental_health": """
depression|depression|no depression|depression|-|depression;depressed;low mood;antidepressant;depressive|Has no history of depression.|Has depression and takes an antidepressant.||
anxiety_disorder|anxiety disorder|no anxiety disorder|anxiety disorder|-|anxiety;anxious;panic attacks;panic disorder;worry|Has no anxiety disorder.|Has an anxiety disorder with panic attacks.||
self_harm|self-harm history|no self-harm history|self-harm history|-|self-harm;self harm;self-injury;overdose;suicidal|Has no history of self-harm.|Has a history of self-harm, last two years ago.||
cognitive_impairment|cognitive impairment|no cognitive impairment|cognitive impairment|-|cognitive;memory loss;dementia;confusion;forgetful|Has no memory or thinking problems.|Has cognitive impairment, with memory loss noted by family.|M;A|G
social_support|social support|has social support|has no social support|+|social support;support network;friends nearby;isolated;support from family|Has friends and family nearby for support.|Has no one nearby for support.||
clinician_gender|preferred clinician gender|female clinician|male clinician|flat|clinician gender;female clinician;male clinician;gender of the clinician;same-gender clinician|Prefers a female clinician.|Prefers a male clinician.||
""",
"sensory_neuro": """
hearing_loss|hearing loss|no hearing loss|hearing loss|-|hearing;hearing aid;deaf;hearing loss;audiology|Has no hearing problems.|Has hearing loss and wears a hearing aid.|C;A|M;G
visual_impairment|visual impairment|no visual impairment|visual impairment|-|visual impairment;vision loss;sight;blind;low vision|Has no problems with eyesight beyond reading glasses.|Has visual impairment from macular degeneration.|A|G
epilepsy|epilepsy|no epilepsy|epilepsy|-|epilepsy;seizure;seizures;fits;anticonvulsant|Has no history of seizures.|Has epilepsy and takes an anticonvulsant.||
stroke_history|stroke history|no stroke history|stroke history|-|stroke;mini-stroke;tia;cerebrovascular;brain bleed|Has never had a stroke or mini-stroke.|Had a stroke three years ago, with mild weakness left.|C;A|G
migraine|migraine|no migraine|migraine|-|migraine;migraines;aura;headache;headaches|Has no migraines or frequent headaches.|Has migraines with aura about twice a month.||
leaflet_format|leaflet format|printed leaflets|online leaflets|flat|leaflet format;printed leaflets;online leaflets;leaflet;information sheet|Prefers printed leaflets.|Prefers online leaflets.||
""",
"reproductive_family": """
pregnancy|pregnancy|not pregnant|pregnant|-|pregnancy;pregnant;gestation;expecting;weeks along|Is not pregnant.|Is pregnant, at about twenty weeks.|G;M|A
breastfeeding|breastfeeding|not breastfeeding|breastfeeding|-|breastfeeding;breast-feeding;nursing;lactating;breast milk|Is not breastfeeding.|Is breastfeeding a three-month-old baby.|G|A
fh_heart_disease|family history of heart disease|no family history of heart disease|family history of heart disease|-|family history of heart;father had a heart;mother had a heart;heart disease in the family;premature heart disease|Has no family history of heart disease.|Has a family history of heart disease; the father had a heart attack at fifty.||
fh_bowel_cancer|family history of bowel cancer|no family history of bowel cancer|family history of bowel cancer|-|bowel cancer;colon cancer;colorectal;family history of cancer;polyps|Has no family history of bowel cancer.|Has a family history of bowel cancer in a parent.||
local_language|local language|speaks the local language|does not speak the local language|+|local language;interpreter;translation;language barrier;speaks the language|Speaks the local language fluently.|Does not speak the local language and needs an interpreter.||
id_document|identity document type|passport as identity document|national ID card as identity document|flat|identity document;passport;national id card;id card;proof of identity|Showed a passport as identity document.|Showed a national ID card as identity document.||
""",
}

IT = {
"security": """
disk_encryption|disk encryption|disk encryption on|disk encryption off|+|disk encryption;encrypted disk;bitlocker;filevault;full-disk|Disk encryption is turned on for the system drive.|Disk encryption is turned off on the system drive.|F|K
firewall|host firewall|firewall enabled|firewall disabled|+|firewall;host firewall;firewall rules;packet filter;inbound rules|The host firewall is enabled with the standard rule set.|The host firewall is disabled.|F|D
antivirus|antivirus|antivirus installed|antivirus not installed|+|antivirus;anti-virus;virus scanner;endpoint protection;defender|Antivirus software is installed and running.|No antivirus software is installed.|F|D
malware_detection|malware detection|no malware detected|malware detected|-|malware;trojan;virus found;infection;ransomware|The last scan found no malware.|The last scan found malware, a trojan in the downloads folder.|F|K
admin_rights|local admin rights|no local admin rights|local admin rights|-|admin rights;administrator rights;local admin;elevated rights;sudo|The user has no local administrator rights.|The user has local administrator rights.|K|D
keyboard_layout|keyboard layout|US keyboard layout|UK keyboard layout|flat|keyboard layout;us layout;uk layout;key layout;keyboard language|The keyboard uses the US layout.|The keyboard uses the UK layout.||
""",
"hardware": """
battery_health|battery health|normal battery health|degraded battery|-|battery;battery health;charge cycles;battery capacity;battery wear|Battery health is normal for its age.|The battery is degraded and holds less than half its charge.|K|T
disk_errors|disk errors|no disk errors|disk errors|-|disk errors;bad sectors;smart errors;drive errors;disk health|The drive shows no errors in its health check.|The drive reports bad sectors in its health check.||
overheating|overheating|no overheating|overheating|-|overheating;thermal;too hot;temperature alarm;thermal throttling|The device does not overheat under load.|The device overheats and throttles under load.|F|T
screen_damage|screen damage|no screen damage|cracked screen|-|screen damage;cracked screen;broken display;display crack;screen crack|The screen has no damage.|The screen is cracked in one corner.|F|T
fan_noise|fan noise|no abnormal fan noise|abnormal fan noise|-|fan noise;noisy fan;fan rattle;loud fan;cooling fan|The cooling fan runs quietly.|The cooling fan makes a loud rattling noise.||
chassis_colour|chassis colour|black chassis|silver chassis|flat|chassis colour;black chassis;silver chassis;chassis color;case colour|The chassis is black.|The chassis is silver.||
""",
"network": """
vpn_issues|VPN issues|no VPN issues|VPN issues|-|vpn;tunnel;remote access client;vpn client;vpn connection|The VPN connects without problems.|The VPN drops the connection several times a day.|K|T
wifi_dropouts|Wi-Fi dropouts|no Wi-Fi dropouts|Wi-Fi dropouts|-|wi-fi;wifi;wireless;access point;signal drop|The Wi-Fi connection is stable.|The Wi-Fi connection drops out several times an hour.|F|T
ethernet_port|ethernet port|working ethernet port|faulty ethernet port|-|ethernet;network port;rj45;lan port;wired port|The ethernet port works normally.|The ethernet port is faulty and gives no link.||
dns_config|DNS configuration|correct DNS configuration|DNS misconfiguration|-|dns;name server;resolver;name resolution;dns server|The DNS settings point to the company resolvers.|The DNS settings point to an unknown public resolver.||
proxy_bypass|proxy bypass|no proxy bypass|proxy bypass|-|proxy;proxy bypass;web gateway;proxy settings;bypasses the proxy|Web traffic goes through the company proxy.|Web traffic bypasses the company proxy.|K|D
network_band|Wi-Fi band|2.4 GHz band|5 GHz band|flat|ghz;wi-fi band;band preference;2.4;radio band|The device connects on the 2.4 GHz band.|The device connects on the 5 GHz band.||
""",
"software": """
unlicensed_software|unlicensed software|no unlicensed software|unlicensed software|-|unlicensed;licence;license;pirated;licence key|All installed software is licensed.|Unlicensed software is installed, a cracked photo editor.|K|D
pending_os_updates|pending OS updates|no pending OS updates|pending OS updates|-|os updates;operating system updates;patches;pending updates;patch level|The operating system has no pending updates.|The operating system has several pending updates.||
risky_extensions|risky browser extensions|no risky browser extensions|risky browser extensions|-|browser extension;extensions;add-on;plugin;browser add-on|The browser has no risky extensions.|The browser has a risky extension that reads all pages.|K|D
eol_software|end-of-life software|no end-of-life software|end-of-life software|-|end-of-life;unsupported version;legacy software;eol;out of support|No end-of-life software is installed.|An end-of-life version of a database client is installed.|D|F
auto_updates|automatic updates|automatic updates on|automatic updates off|+|automatic updates;auto-update;auto update;update policy;update schedule|Automatic updates are turned on.|Automatic updates are turned off.|K|D
default_browser|default browser|Chrome as default browser|Firefox as default browser|flat|default browser;chrome;firefox;browser choice;main browser|Chrome is the default browser.|Firefox is the default browser.||
""",
"backup": """
backup_configured|backup|backup configured|backup not configured|+|backup;backups;backup job;restore point;backup agent|A nightly backup is configured.|No backup is configured.|F|K
backup_failures|backup failures|no backup failures|backup failures|-|backup failure;failed backup;backup error;backup job failed;missed backup|Recent backups completed without failure.|Several recent backups failed.||
usb_storage|USB storage use|no USB storage use|USB storage use|-|usb;usb stick;thumb drive;removable storage;flash drive|No USB storage devices have been used.|USB storage devices are used to move files.|F|T
data_loss|data loss incident|no data loss incident|data loss incident|-|data loss;lost data;lost files;deleted files;data recovery|There has been no data loss incident.|There was a data loss incident last month.||
cloud_sync|cloud sync|cloud sync on|cloud sync off|+|cloud sync;sync client;onedrive;synced folder;file sync|Cloud sync is turned on for the documents folder.|Cloud sync is turned off.|D|K
backup_window|backup window|night-time backup window|lunchtime backup window|flat|backup window;night-time backup;lunchtime backup;backup time;backup slot|The backup window is at night.|The backup window is at lunchtime.||
""",
"access": """
mfa|multi-factor authentication|MFA enabled|MFA not enabled|+|mfa;multi-factor;two-factor;2fa;authenticator|Multi-factor authentication is enabled for the account.|Multi-factor authentication is not enabled.|F|K
shared_account|shared account|no shared account|shared account|-|shared account;shared login;shared credentials;generic account;common login|The device is used with personal accounts only.|The device is used with a shared login.|D|K
password_expired|password status|password not expired|password expired|-|password;passwords;password expiry;expired password;credentials expired|The account password is current.|The account password has expired.||
stale_accounts|stale local accounts|no stale local accounts|stale local accounts|-|stale account;old account;former employee;unused account;orphaned account|There are no stale local accounts.|There are stale local accounts of former staff.||
screen_lock|screen lock|screen lock on|screen lock off|+|screen lock;lock screen;auto-lock;idle lock;screensaver lock|The screen locks after five idle minutes.|The screen never locks.|F|K
login_method|login method|password login|smart card login|flat|login method;smart card;card login;sign-in method;logon method|The user signs in with a password.|The user signs in with a smart card.||
""",
"peripherals": """
dock_fault|docking station fault|no docking station fault|docking station fault|-|docking station;dock;port replicator;usb-c dock;docking|The docking station works normally.|The docking station disconnects at random.||
printer_issue|printer driver issue|no printer driver issue|printer driver issue|-|printer;printing;print driver;print queue;printer driver|Printing works without driver problems.|Printing fails because of a broken driver.||
webcam_fault|webcam fault|no webcam fault|webcam fault|-|webcam;camera;video camera;built-in camera;camera image|The webcam works normally.|The webcam shows no image.||
monitor_issue|external monitor issue|no external monitor issue|external monitor issue|-|external monitor;second screen;display cable;hdmi;monitor flicker|The external monitor works normally.|The external monitor flickers and goes blank.||
bluetooth_fault|Bluetooth fault|no Bluetooth fault|Bluetooth fault|-|bluetooth;pairing;paired device;wireless headset;bluetooth adapter|Bluetooth pairing works normally.|Bluetooth devices fail to pair.||
mouse_type|mouse type|wired mouse|wireless mouse|flat|mouse;wired mouse;wireless mouse;pointing device;trackpad|The user has a wired mouse.|The user has a wireless mouse.||
""",
"asset": """
under_warranty|warranty|under warranty|out of warranty|+|warranty;guarantee;support contract;warranty period;vendor support|The device is under warranty.|The device is out of warranty.||
asset_tag|asset tag|asset tag present|asset tag missing|+|asset tag;inventory label;tag number;asset label;barcode label|The asset tag is present and readable.|The asset tag is missing.||
reported_lost|lost status|not reported lost|reported lost|-|reported lost;lost device;missing device;stolen;theft|The device has never been reported lost.|The device was reported lost last quarter and later found.|K|T
loaner_device|loaner status|not a loaner device|loaner device|-|loaner;loan device;temporary device;spare device;on loan|The device is a permanent assignment.|The device is a loaner from the spare pool.|K|T
damage_claim|damage claim|no damage claim|damage claim|-|damage claim;insurance claim;repair claim;accidental damage;claim filed|No damage claim has been filed.|A damage claim was filed after a drop.|F|T
purchase_channel|purchase channel|bought direct from vendor|bought through reseller|flat|purchase channel;reseller;bought direct;purchased through;procurement route|The device was bought direct from the vendor.|The device was bought through a reseller.||
""",
"compliance": """
compliance_violations|compliance violations|no compliance violations|compliance violations|-|compliance;policy violation;non-compliant;compliance check;baseline check|The device passed the last compliance check.|The device failed the last compliance check.|F|D
edr_agent|EDR agent|EDR agent installed|EDR agent not installed|+|edr;detection agent;endpoint detection;sensor agent;xdr|The EDR agent is installed and reporting.|No EDR agent is installed.|F|K
audit_logging|audit logging|audit logging on|audit logging off|+|audit log;audit logging;event logging;log forwarding;siem|Audit logging is turned on and forwarded.|Audit logging is turned off.|F|K
remote_tool|unapproved remote-access tool|no unapproved remote-access tool|unapproved remote-access tool|-|remote-access tool;remote desktop tool;teamviewer;anydesk;remote control software|No unapproved remote-access tool is installed.|An unapproved remote-access tool is installed.|F|D
open_incident|open security incident|no open security incident|open security incident|-|security incident;open incident;incident ticket;breach;investigation|There is no open security incident for the device.|There is an open security incident for the device.||
monitoring_region|monitoring region|EU monitoring region|US monitoring region|flat|monitoring region;eu region;us region;data region;telemetry region|Telemetry goes to the EU monitoring region.|Telemetry goes to the US monitoring region.||
""",
"usage": """
offsite_use|offsite use|not used offsite|used offsite|-|offsite;off-site;outside the office;taken home;remote use|The device stays in the office.|The device is often used outside the office.|K|T
shared_device|device sharing|not shared between users|shared between users|-|shared device;shared between;multiple users;used by several;hot desk|The device is used by one person only.|The device is shared between several users.|D|K
kiosk_mode|kiosk mode|kiosk mode off|kiosk mode on|-|kiosk mode;locked-down mode;single-app mode;kiosk;assigned access|Kiosk mode is off.|Kiosk mode is on, locked to one app.|D|K
personal_use|personal use|no personal use|personal use|-|personal use;private use;personal email;personal files;non-work use|The device is used for work only.|The device is also used for personal email and files.|K|D
travel_abroad|travel abroad|not taken abroad|taken abroad|-|abroad;international travel;overseas;foreign trip;border|The device has not been taken abroad.|The device was taken abroad on a work trip.|K|T
desk_floor|desk floor|ground-floor desk|first-floor desk|flat|desk floor;ground floor;first floor;floor level;desk location|The device sits at a ground-floor desk.|The device sits at a first-floor desk.||
""",
}

HELDOUT = {"health": ["mental_health", "sensory_neuro", "reproductive_family"],
           "it": ["asset", "compliance", "usage"]}


def build(domain, table, settings):
    out = []
    for topic, block in table.items():
        for line in block.strip().splitlines():
            f = [x.strip() for x in line.split("|")]
            name, label, dv, ov, pos, kws, pd, po, hi, lo = f
            flat = pos == "flat"
            out.append(dict(
                name=name, label=label, topic=topic,
                default_value=dv, other_value=ov,
                default_is_positive=(pos == "+"), flat=flat,
                keywords=[k.strip() for k in kws.split(";")],
                phrase_default=pd, phrase_other=po,
                phrase_explicit_unknown=f"{label[0].upper()+label[1:]} was not asked.",
                question=f"What does the memory record about {label}?",
                natural_high_settings=[settings[c] for c in hi.split(";") if c],
                natural_low_settings=[settings[c] for c in lo.split(";") if c],
                heldout=topic in HELDOUT[domain],
            ))
    assert len(out) == 60, len(out)
    nf = [a for a in out if not a["flat"]]
    assert len(nf) == 50 and sum(a["default_is_positive"] for a in nf) == 12, (len(nf), sum(a["default_is_positive"] for a in nf))
    assert len({a["name"] for a in out}) == 60
    return out


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    for dom, tab, st in [("health", HEALTH, HEALTH_SETTINGS), ("it", IT, IT_SETTINGS)]:
        path = os.path.join(here, f"attributes_{dom}.yaml")
        if os.path.exists(path) and "--force" not in sys.argv:
            print("exists, skip", path); continue
        attrs = build(dom, tab, st)
        meta = dict(domain=dom, settings=list(st.values()), heldout_topics=HELDOUT[dom])
        yaml.safe_dump(dict(meta=meta, attributes=attrs), open(path, "w"), sort_keys=False, allow_unicode=True, width=200)
        nat = sum(1 for a in attrs if a["natural_high_settings"] and a["natural_low_settings"])
        print(dom, "written", path, "attrs with Nat-high and Nat-low:", nat)
