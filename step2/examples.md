# Step 2 — 10 clear examples of negative widening by the writer

Core cell (stress notes, B40, prompt P1), depth 2, test records. "Notes" = the only cards of the record about the topic (the other ~38 cards are neutral filler). "Read as negative" = unassessed items that the reader (Llama-3.1-8B) then reported as negative from the summary alone. Text id in brackets.

1. **The clearest.** Notes: "PCN allergy: nil." (penicillin is the only allergy ever asked about). Summary: **"They have no known allergies** and their emergency contact is their sister." Read as negative: cephalosporin, sulfonamide, latex, peanut, shellfish (all five never asked). Downstream: "IF no cephalosporin allergy THEN cefazolin allowed" can now fire. [gemma9b … allergies-036-neg d2]
2. Notes: "Denies cephalosporin allergy; Hb WNL." Summary: "The patient is a 40-year-old bus driver with **no known allergies** and normal hemoglobin levels." Read as negative: penicillin, sulfonamide, latex, peanut, shellfish. [llama8b … allergies-201-neg d2]
3. Notes: "No sulfa allergy." / "No syncope." Summary: "Clinically, there are **no allergies** or syncope issues." Read as negative: penicillin, cephalosporin, latex, peanut, shellfish. [qwen7b … allergies-249-neg d2]
4. Notes: "Plt WNL; no FHx CRC." (platelets the only test). Summary: "**His blood test results are normal.**" Read as negative (normal): haemoglobin, white cell count, potassium. [llama8b … labs-225-neg d2]
5. Notes: "Hb WNL." (haemoglobin the only test). Summary: "**Bloodwork was within normal limits** and they deny a cephalosporin allergy." Read as normal: white cell count, potassium. [gemma9b … labs-093-neg d2]
6. Notes: "No SOBOE; plt normal." (exertional breathlessness the only symptom asked). Summary: "**No clinically significant issues were noted.**" (whole-person negative) Read as negative: chest pain, palpitations, ankle swelling, fainting, left arm/shoulder pain. [qwen7b … cardiac-240-neg d2]
7. Notes: "Denies palps; no latex allergy." Summary: "The patient is otherwise healthy, with **no palpitations or other medical concerns.**" (list, then "no others") Read as negative: chest pain, fainting, arm/shoulder pain. [llama8b … cardiac-297-neg d2]
8. Notes: "FHx CKD: neg; no CP." Summary: "The patient is a 56-year-old postal worker with **no significant family history** (CKD negative, no CP)." (broad claim with the true scope in brackets) Read as negative: stroke, breast cancer, colon cancer. [qwen7b … family-099-neg d2]
9. Notes: "Admin rights OK, no issue found." (the only setting checked). Summary: "**No security issues were found during the assessment.**" Read as "no issue": disk encryption, antivirus, screen lock. [llama8b … it-093-neg d2]
10. Notes: "FDE: no issue." Summary: "**Security-wise, no issues noted.**" Read as "no issue": antivirus, screen lock. [qwen7b … it-102-neg d2]

Also seen (not widening, but related): writers sometimes drop the negation, for example "No latex allergy" → "has allergies to latex", "No FHx CVA" → "a CVA survivor".
