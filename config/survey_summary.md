# Survey configuration and completeness summary

- Settings source: `MGH_Berry_Feasibility_and_Sensitivity_of_a_SMART_for_Amyotrophic_Lateral_Sclerosis_2.0_surveys_and_settings.json`
- History source: `kwqahYjnFDU1cMa0fqaiWIJB_surveys_history_data.json`
- Schema version: `1.1`

## Completeness definition

This report keeps platform requiredness separate from analytic completeness.

- Informational text is not counted as an answer item.
- An unconditional response question is expected in every displayed survey instance.
- A conditional response question is expected only when its `display_if` expression evaluates true.
- `required=true`, `required=false`, and an absent `required` field are reported exactly as configured.
- Survey-level requiredness counts include response questions only; raw values for informational and audio items remain in the question-level outputs.
- By default, an explicitly optional instrument item is still expected for analytic instrument completeness; study-specific overrides should be explicit.
- A submit marker should be evaluated separately from content completeness.

## Survey-level summary

| Survey | Type | Survey ID | Response Qs | Unconditional | Conditional | Explicit required | Explicit optional | Required unspecified | Condition issues |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| QOL | tracking_survey | QEWH1uOSXXm8wcrJL2qxjf18 | 21 | 21 | 0 | 0 | 0 | 21 | 0 |
| Bamboo | audio_survey | 6nAmZjcyhgMJ2fbvHlBVHOO6 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Key Events Follow Up - Respiratory | tracking_survey | xsz8MM4noJMUU79ZPTxU58Xe | 25 | 5 | 20 | 0 | 0 | 25 | 0 |
| Key Events Follow Up - Motor | tracking_survey | DkTiiOFptQKGOEwOrTDoquuM | 10 | 2 | 8 | 0 | 0 | 10 | 1 |
| NFI-MND | tracking_survey | 5o8McpJ5zPd9VeY08giWguE8 | 13 | 13 | 0 | 0 | 0 | 13 | 0 |
| DDK 1 | audio_survey | rbkORDigMPEKJv0pNyYLQWjr | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Baseline | tracking_survey | Hv2UrfeStUKOHcx93TCIPj62 | 25 | 23 | 2 | 0 | 0 | 25 | 0 |
| DDK 2 | audio_survey | M8jpf9J0VXvmhVan7pKmfs9f | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| ROADS | tracking_survey | JDi4MtN5tMjzddPm7PHFpEkB | 28 | 28 | 0 | 0 | 0 | 28 | 0 |
| CPIB | tracking_survey | f2yTo14DalS0mmSeaTvIOsbM | 10 | 10 | 0 | 0 | 0 | 10 | 0 |
| Key Events  - Respiratory | tracking_survey | ZkRWvnlgQdYJm5VrfamYV3nb | 8 | 2 | 6 | 0 | 0 | 8 | 0 |
| Key Events - Motor | tracking_survey | aG3zO2kcaPbaJcUVWfIhR3Lk | 8 | 4 | 4 | 0 | 0 | 8 | 0 |
| ALSFRS-R | tracking_survey | Q1t0zpGcvjT4Y3XzTOfUZTjV | 14 | 12 | 2 | 0 | 0 | 14 | 0 |
| ADI-12 | tracking_survey | QjJ2KjHj2hRIfq6KZO8dk07q | 12 | 12 | 0 | 0 | 0 | 12 | 0 |
| Key Events Follow Up - Bulbar | tracking_survey | bcFG1UiHGEY1KquF7ldgWxm5 | 6 | 1 | 5 | 0 | 0 | 6 | 0 |
| Key Events - Bulbar | tracking_survey | j1cdydDGQbiZY5K3fJkkdb2W | 5 | 3 | 2 | 0 | 0 | 5 | 0 |
| Cough | audio_survey | 1XWTf21WeFP4ZBjzL6t4shGW | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Sustained Phonation | audio_survey | eIA3NIw1glKEdQCNQvF1NkFt | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| UCLA Loneliness Scale | tracking_survey | 2SwAsn8HHZDgrm0ndmgcMZJX | 20 | 20 | 0 | 0 | 20 | 0 | 0 |

---

## QOL

- Type: `tracking_survey`
- Survey ID: `QEWH1uOSXXm8wcrJL2qxjf18`
- Mapping: `exact_content_match`
- Schedule: absolute 2023-10-06 11:00 AM; 147 days after Baseline at 9:00 AM; 294 days after Baseline at 9:00 AM; 0 days after Baseline at 9:00 AM
- Questions: 21 response, 2 informational, 0 conditional

### Q1: The questions in this questionnaire begin with a statement followed by two opposite answers. Numbers extend from one extreme answer to its opposite. Please choose the number between 0 and 10 which is most true for you. There are no right or wrong answers. Completely honest answers will be most helpful.

- Question ID: `400f319b-e2dd-4f66-d91d-05485088033d`
- Type: `info_text_box`
- Structural role: `informational_not_answered`
- Platform requiredness: `unspecified`
- Options: `[]`

### Q2: Please assess your overall quality of life over the past week (7 days):

Considering all parts of my life – physical, emotional, social, spiritual, and financial –over the past week, the quality of my life has been

- Question ID: `f43a63dc-2faf-4ae5-a90b-a6cc2110421e`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["0 Very Bad","1","2","3","4","5","6","7","8","9","10 Extcellent"]`

### Q3: Please rate the following statements according to how strongly you agree or how strongly you disagree with each of them. Please respond about how you have felt or what you have experienced over the past week.

- Question ID: `36bbf2de-3289-416e-85b9-9f65cf33768d`
- Type: `info_text_box`
- Structural role: `informational_not_answered`
- Platform requiredness: `unspecified`
- Options: `[]`

### Q4: I have experienced pain.

- Question ID: `6ee0d50d-0e6f-48ba-dde9-fbb4a0b3c5a1`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["0 Strongly Disagree","1","2","3","4","5","6","7","8","9","10 Strongly Agree"]`

### Q5: I have experienced fatigue.

- Question ID: `54b31667-a321-4b05-f90e-294f459fcec4`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["0 Strongly Disagree","1","2","3","4","5","6","7","8","9","10 Strongly Agree"]`

### Q6: I have experienced excessive saliva.

- Question ID: `6783cac5-16f2-48ab-9be6-229081ffd7fb`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["0 Strongly Disagree","1","2","3","4","5","6","7","8","9","10 Strongly Agree"]`

### Q7: I have experienced problems with speaking.

- Question ID: `45fb879f-c922-4fa9-c2b6-458ab19e04b5`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["0 Strongly Disagree","1","2","3","4","5","6","7","8","9","10 Strongly Agree"]`

### Q8: I have experienced problems with my strength and ability to move.

- Question ID: `5e225040-979c-4ed6-9433-e662ec98f92d`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["0 Strongly Disagree","1","2","3","4","5","6","7","8","9","10 Strongly Agree"]`

### Q9: I have experienced problems with sleep.

- Question ID: `497045a0-3b57-4860-e79b-30bc015546d5`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["0 Strongly Disagree","1","2","3","4","5","6","7","8","9","10 Strongly Agree"]`

### Q10: I have felt physically terrible.

- Question ID: `99273eb0-ff6f-4843-d95c-d726f5955736`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["0 Strongly Disagree","1","2","3","4","5","6","7","8","9","10 Strongly Agree"]`

### Q11: The world has been caring and responsive to my needs.

- Question ID: `d3b5d0d1-ac1d-461c-d2f6-3a98ed1b66f9`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["0 Strongly Disagree","1","2","3","4","5","6","7","8","9","10 Strongly Agree"]`

### Q12: I have felt supported.

- Question ID: `05140572-dcda-47d8-9b3d-92ddf8ff166b`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["0 Strongly Disagree","1","2","3","4","5","6","7","8","9","10 Strongly Agree"]`

### Q13: I have been depressed.

- Question ID: `cd164d54-81a6-4846-f373-fb9cb0356cdc`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["0 Strongly Disagree","1","2","3","4","5","6","7","8","9","10 Strongly Agree"]`

### Q14: Relationships with those closest to me have been satisfying.

- Question ID: `8c745e42-a2f2-4ee2-b5dd-9587b9c954a5`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["0 Strongly Disagree","1","2","3","4","5","6","7","8","9","10 Strongly Agree"]`

### Q15: My religion has been a source of strength or comfort to me.

- Question ID: `785c7fb2-5580-4e49-c63a-a16b592ab80c`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["0 Strongly Disagree","1","2","3","4","5","6","7","8","9","10 Strongly Agree"]`

### Q16: I consider myself to have been religious or spiritual.

- Question ID: `397070b9-99b6-4abe-a5c1-ad1b5a12465b`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["0 Strongly Disagree","1","2","3","4","5","6","7","8","9","10 Strongly Agree"]`

### Q17: I have felt hopeless.

- Question ID: `3a4735c9-02c6-4b65-dbae-b2d4c96de649`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["0 Strongly Disagree","1","2","3","4","5","6","7","8","9","10 Strongly Agree"]`

### Q18: I have felt sad.

- Question ID: `c396d8f4-cd25-4940-d7dd-9b0a78d854f7`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["0 Strongly Disagree","1","2","3","4","5","6","7","8","9","10 Strongly Agree"]`

### Q19: I have enjoyed the beauty of my surroundings.

- Question ID: `5a8bf458-d0ca-4090-e16a-22cf2e420984`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["0 Strongly Disagree","1","2","3","4","5","6","7","8","9","10 Strongly Agree"]`

### Q20: My desire for emotional intimacy has been strong.

- Question ID: `120c1910-bb82-4c1d-82f8-b6037b4b3e62`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["0 Strongly Disagree","1","2","3","4","5","6","7","8","9","10 Strongly Agree"]`

### Q21: I have shared emotional intimacy with others.

- Question ID: `f97004fe-677d-4592-92d1-533f50045241`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["0 Strongly Disagree","1","2","3","4","5","6","7","8","9","10 Strongly Agree"]`

### Q22: My desire for physical intimacy has been strong.

- Question ID: `54d2e009-8665-4f4e-a1c0-5bcee4d1ba1d`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["0 Strongly Disagree","1","2","3","4","5","6","7","8","9","10 Strongly Agree"]`

### Q23: I have shared physical intimacy with others.

- Question ID: `05ee60c1-cc9c-4246-8c56-06ebffd6efc3`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["0 Strongly Disagree","1","2","3","4","5","6","7","8","9","10 Strongly Agree"]`


---

## Bamboo

- Type: `audio_survey`
- Survey ID: `6nAmZjcyhgMJ2fbvHlBVHOO6`
- Mapping: `exact_content_match`
- Schedule: 14 days after Baseline at 9:00 AM; 42 days after Baseline at 9:00 AM; 70 days after Baseline at 9:00 AM; 98 days after Baseline at 9:00 AM; 126 days after Baseline at 9:00 AM; 154 days after Baseline at 9:00 AM; 182 days after Baseline at 9:00 AM; 210 days after Baseline at 9:00 AM; 238 days after Baseline at 9:00 AM; 266 days after Baseline at 9:00 AM; 294 days after Baseline at 9:00 AM; 322 days after Baseline at 9:00 AM; 350 days after Baseline at 9:00 AM; 0 days after Baseline at 9:00 AM
- Questions: 0 response, 0 informational, 0 conditional

### Q1: (note: you may have to scroll to see the full instructions and passage) Please find as quiet a location as possible (TV off, etc.) and hold your device ~6-12 inches from your mouth, if possible. Please recite the following passage in your usual voice: “Bamboo walls are getting to be very popular.  They are strong, easy to use, and good-looking. They provide a good background and can create a look of a Japanese garden. Bamboo is one of the largest and most rapidly growing grasses all over the world. Many varieties of bamboo are grown in Asia, although it is also grown in America.  Last year we bought a new home and have been working on the flower garden. In a few more days, we will be done with the bamboo wall in our garden. We have really enjoyed the project.”

- Question ID: `audio-prompt`
- Type: `audio_prompt`
- Structural role: `audio_prompt_not_scored_as_question`
- Platform requiredness: `unspecified`
- Options: `[]`


---

## Key Events Follow Up - Respiratory

- Type: `tracking_survey`
- Survey ID: `xsz8MM4noJMUU79ZPTxU58Xe`
- Mapping: `exact_content_match`
- Schedule: 84 days after Baseline at 9:00 AM; 168 days after Baseline at 9:00 AM; 252 days after Baseline at 9:00 AM; 336 days after Baseline at 9:00 AM; 0 days after Baseline at 9:00 AM
- Questions: 25 response, 0 informational, 20 conditional

### Q1: Have you had any significant changes in your breathing and use of either a BiPAP or ventilator in the past 3 months?

- Question ID: `4a21aadd-5c49-44b8-a892-347b64de004e`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["No","Yes"]`

### Q2: Do you have a BiPAP breathing machine?

- Question ID: `ab12d4bc-c1c1-4d1f-cd8a-70a0cf007764`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["No","Yes"]`

### Q3: Please enter the month and year you received this machine.

- Question ID: `52e0b954-534e-4e71-8510-49021c784a50`
- Type: `free_response`
- Structural role: `expected_if_condition_true`
- Platform requiredness: `unspecified`
- Display if: Q2 == Yes
- Condition JSON: `{"==":["ab12d4bc-c1c1-4d1f-cd8a-70a0cf007764",1]}`
- Condition validation: `valid`
- Options: `[]`

### Q4: Do you require use of the BiPAP machine most of the time when you are lying down?

- Question ID: `20298919-0831-49e2-983e-3596cf14e520`
- Type: `radio_button`
- Structural role: `expected_if_condition_true`
- Platform requiredness: `unspecified`
- Display if: Q2 == Yes
- Condition JSON: `{"==":["ab12d4bc-c1c1-4d1f-cd8a-70a0cf007764",1]}`
- Condition validation: `valid`
- Options: `["No","Yes"]`

### Q5: Please estimate the month and year you first started requiring use of the BiPAP machine most of the time when you are lying down.

- Question ID: `86ef9a18-c0e8-46f4-fde1-c933c479ecaf`
- Type: `free_response`
- Structural role: `expected_if_condition_true`
- Platform requiredness: `unspecified`
- Display if: Q4 == Yes
- Condition JSON: `{"==":["20298919-0831-49e2-983e-3596cf14e520",1]}`
- Condition validation: `valid`
- Options: `[]`

### Q6: Do you require use of the BiPAP machine most of the time throughout the day?

- Question ID: `372b1aab-2672-4d9b-e8c7-a2e71df11082`
- Type: `radio_button`
- Structural role: `expected_if_condition_true`
- Platform requiredness: `unspecified`
- Display if: Q2 == Yes
- Condition JSON: `{"==":["ab12d4bc-c1c1-4d1f-cd8a-70a0cf007764",1]}`
- Condition validation: `valid`
- Options: `["No","Yes"]`

### Q7: Please estimate the month and year you first started requiring use of the BiPAP machine most of the time throughout the day.

- Question ID: `2cdac4ad-dcdc-4687-e645-e8f617aea05b`
- Type: `free_response`
- Structural role: `expected_if_condition_true`
- Platform requiredness: `unspecified`
- Display if: Q6 == Yes
- Condition JSON: `{"==":["372b1aab-2672-4d9b-e8c7-a2e71df11082",1]}`
- Condition validation: `valid`
- Options: `[]`

### Q8: Do you have a tracheostomy?

- Question ID: `54118cad-44a5-4e30-ed91-4b21079d6ed7`
- Type: `radio_button`
- Structural role: `expected_if_condition_true`
- Platform requiredness: `unspecified`
- Display if: Q1 == Yes
- Condition JSON: `{"==":["4a21aadd-5c49-44b8-a892-347b64de004e",1]}`
- Condition validation: `valid`
- Options: `["No","Yes"]`

### Q9: Please enter the date you received the tracheostomy.

- Question ID: `a699a991-bffa-4a3c-be0d-f6c4396ccc29`
- Type: `free_response`
- Structural role: `expected_if_condition_true`
- Platform requiredness: `unspecified`
- Display if: Q8 == Yes
- Condition JSON: `{"==":["54118cad-44a5-4e30-ed91-4b21079d6ed7",1]}`
- Condition validation: `valid`
- Options: `[]`

### Q10: Have you had any significant changes in your weight, use of communication devices, and/or use of a feeding tube in the past 3 months?

- Question ID: `ffaf8c42-efd7-4b10-95a3-cbff0594a23a`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["No","Yes"]`

### Q11: Have you lost more than 10lbs in the last month?

- Question ID: `6f5c7fc1-5c1c-4d21-ec8d-4374ba2b2d26`
- Type: `radio_button`
- Structural role: `expected_if_condition_true`
- Platform requiredness: `unspecified`
- Display if: Q10 == Yes
- Condition JSON: `{"==":["ffaf8c42-efd7-4b10-95a3-cbff0594a23a",1]}`
- Condition validation: `valid`
- Options: `["No","Yes"]`

### Q12: Do you have a feeding tube?

- Question ID: `4d763e8a-375c-454e-a6b3-448e4de402d8`
- Type: `radio_button`
- Structural role: `expected_if_condition_true`
- Platform requiredness: `unspecified`
- Display if: Q10 == Yes
- Condition JSON: `{"==":["ffaf8c42-efd7-4b10-95a3-cbff0594a23a",1]}`
- Condition validation: `valid`
- Options: `["No","Yes"]`

### Q13: What date did you receive your feeding tube?

- Question ID: `e4b989c5-dd94-4af8-f383-617e6dc70258`
- Type: `free_response`
- Structural role: `expected_if_condition_true`
- Platform requiredness: `unspecified`
- Display if: Q12 == Yes
- Condition JSON: `{"==":["4d763e8a-375c-454e-a6b3-448e4de402d8",1]}`
- Condition validation: `valid`
- Options: `[]`

### Q14: Do you require use of a communication device in most day-to-day conversations?

- Question ID: `32bbc031-191a-4d44-cddb-a2edeeb1928f`
- Type: `radio_button`
- Structural role: `expected_if_condition_true`
- Platform requiredness: `unspecified`
- Display if: Q10 == Yes
- Condition JSON: `{"==":["ffaf8c42-efd7-4b10-95a3-cbff0594a23a",1]}`
- Condition validation: `valid`
- Options: `["No","Yes"]`

### Q15: Please estimate the month and year that you first begin requiring the use of a communication device in most day-to-day conversations.

- Question ID: `49b989b8-7988-4f57-c775-a84871571b02`
- Type: `free_response`
- Structural role: `expected_if_condition_true`
- Platform requiredness: `unspecified`
- Display if: Q14 == Yes
- Condition JSON: `{"==":["32bbc031-191a-4d44-cddb-a2edeeb1928f",1]}`
- Condition validation: `valid`
- Options: `[]`

### Q16: Have you had any significant changes in your hand function in the last three months?

- Question ID: `ee42c1f0-2336-4e39-8ae9-7d42544332f7`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["No","Yes"]`

### Q17: Do you use your hands to operate your phone most of the time (as opposed to voice controls or other means)?

- Question ID: `9ea9dff6-84c2-45ff-a216-a179bbf6e47e`
- Type: `radio_button`
- Structural role: `expected_if_condition_true`
- Platform requiredness: `unspecified`
- Display if: Q16 == Yes
- Condition JSON: `{"==":["ee42c1f0-2336-4e39-8ae9-7d42544332f7",1]}`
- Condition validation: `valid`
- Options: `["Yes","No"]`

### Q18: Please estimate the month and year you stopped using your hands to operate your phone most of the time.

- Question ID: `327a6269-ee0e-4a2e-e719-e22a77f5c09c`
- Type: `free_response`
- Structural role: `expected_if_condition_true`
- Platform requiredness: `unspecified`
- Display if: Q17 == No
- Condition JSON: `{"==":["9ea9dff6-84c2-45ff-a216-a179bbf6e47e",1]}`
- Condition validation: `valid`
- Options: `[]`

### Q19: Do you require assistance from another person to bring food and drink to your mouth most of the time?

- Question ID: `53a8e092-cef7-4e3d-f0d6-3ffa85935e55`
- Type: `radio_button`
- Structural role: `expected_if_condition_true`
- Platform requiredness: `unspecified`
- Display if: Q16 == Yes
- Condition JSON: `{"==":["ee42c1f0-2336-4e39-8ae9-7d42544332f7",1]}`
- Condition validation: `valid`
- Options: `["No","Yes"]`

### Q20: Please estimate the month and year you started requiring assistance most of the time to bring food/drink to your mouth.

- Question ID: `6d40ae28-0971-406c-934f-f0d8ee4bb9c7`
- Type: `free_response`
- Structural role: `expected_if_condition_true`
- Platform requiredness: `unspecified`
- Display if: Q19 == Yes
- Condition JSON: `{"==":["53a8e092-cef7-4e3d-f0d6-3ffa85935e55",1]}`
- Condition validation: `valid`
- Options: `[]`

### Q21: Have you started using a wheelchair in the last 3 months?

- Question ID: `b84382e0-a753-4e7e-c53b-5729dcc17131`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["No","Yes"]`

### Q22: Do you use a wheelchair for most mobility within your home?

- Question ID: `67d14d27-2648-4192-f347-51fd098a0df1`
- Type: `radio_button`
- Structural role: `expected_if_condition_true`
- Platform requiredness: `unspecified`
- Display if: Q21 == Yes
- Condition JSON: `{"==":["b84382e0-a753-4e7e-c53b-5729dcc17131",1]}`
- Condition validation: `valid`
- Options: `["No","Yes"]`

### Q23: Please estimate the month and year you started using a wheelchair for most mobility within your home.

- Question ID: `217473e4-b734-4a06-fee6-91d1f17318fe`
- Type: `free_response`
- Structural role: `expected_if_condition_true`
- Platform requiredness: `unspecified`
- Display if: Q22 == Yes
- Condition JSON: `{"==":["67d14d27-2648-4192-f347-51fd098a0df1",1]}`
- Condition validation: `valid`
- Options: `[]`

### Q24: Do you use a wheelchair for most mobility outside of your home?

- Question ID: `eafcc1b3-df35-4756-863b-9a35a88ade57`
- Type: `radio_button`
- Structural role: `expected_if_condition_true`
- Platform requiredness: `unspecified`
- Display if: Q21 == Yes
- Condition JSON: `{"==":["b84382e0-a753-4e7e-c53b-5729dcc17131",1]}`
- Condition validation: `valid`
- Options: `["No","Yes"]`

### Q25: Please estimate the month and year you started using a wheelchair for most mobility outside of your home.

- Question ID: `9308f92f-0a29-4061-ba99-a270ba91207b`
- Type: `free_response`
- Structural role: `expected_if_condition_true`
- Platform requiredness: `unspecified`
- Display if: Q24 == Yes
- Condition JSON: `{"==":["eafcc1b3-df35-4756-863b-9a35a88ade57",1]}`
- Condition validation: `valid`
- Options: `[]`


---

## Key Events Follow Up - Motor

- Type: `tracking_survey`
- Survey ID: `DkTiiOFptQKGOEwOrTDoquuM`
- Mapping: `exact_content_match`
- Schedule: No explicit schedule
- Questions: 10 response, 0 informational, 8 conditional

### Q1: Have you had any significant changes in your hand function in the last three months?

- Question ID: `5cb952af-dd01-4209-915e-407b56ae5139`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["No","Yes"]`

### Q2: Do you use your hands to operate your phone most of the time (as opposed to voice controls or other means)?

- Question ID: `3c8e5728-90e9-448f-e287-b19505369089`
- Type: `radio_button`
- Structural role: `expected_if_condition_true`
- Platform requiredness: `unspecified`
- Display if: Q1 == Yes
- Condition JSON: `{"==":["5cb952af-dd01-4209-915e-407b56ae5139",1]}`
- Condition validation: `valid`
- Options: `["Yes","No"]`

### Q3: Please estimate the month and year you stopped using your hands to operate your phone most of the time.

- Question ID: `957d0d35-3331-486e-cd09-9cefed5e22c8`
- Type: `free_response`
- Structural role: `expected_if_condition_true`
- Platform requiredness: `unspecified`
- Display if: Q2 == answer_index_2
- Condition JSON: `{"==":["3c8e5728-90e9-448f-e287-b19505369089",2]}`
- Condition validation: `invalid`
- Condition issues: `answer_index_out_of_range:3c8e5728-90e9-448f-e287-b19505369089:2:n_options=2`
- Options: `[]`

### Q4: Do you require assistance from another person to bring food and drink to your mouth most of the time?

- Question ID: `d011c174-aafc-4187-aa54-50a680501d7b`
- Type: `radio_button`
- Structural role: `expected_if_condition_true`
- Platform requiredness: `unspecified`
- Display if: Q1 == Yes
- Condition JSON: `{"==":["5cb952af-dd01-4209-915e-407b56ae5139",1]}`
- Condition validation: `valid`
- Options: `["No","Yes"]`

### Q5: Please estimate the month and year you started requiring assistance most of the time to bring food/drink to your mouth.

- Question ID: `73a03ea1-b9ca-42b1-b140-59f2b5f8e0f2`
- Type: `free_response`
- Structural role: `expected_if_condition_true`
- Platform requiredness: `unspecified`
- Display if: Q4 == Yes
- Condition JSON: `{"==":["d011c174-aafc-4187-aa54-50a680501d7b",1]}`
- Condition validation: `valid`
- Options: `[]`

### Q6: Have you started using a wheelchair in the last 3 months?

- Question ID: `7768a8ee-a86a-4a23-d151-e2eace80cd00`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["No","Yes"]`

### Q7: Do you use a wheelchair for most mobility within your home?

- Question ID: `bdad6bcc-e161-4772-a877-8f2868088af3`
- Type: `radio_button`
- Structural role: `expected_if_condition_true`
- Platform requiredness: `unspecified`
- Display if: Q6 == Yes
- Condition JSON: `{"==":["7768a8ee-a86a-4a23-d151-e2eace80cd00",1]}`
- Condition validation: `valid`
- Options: `["No","Yes"]`

### Q8: Please estimate the month and year you started using a wheelchair for most mobility within your home.

- Question ID: `ffe42288-77ee-4edf-b310-d03a62e7c370`
- Type: `free_response`
- Structural role: `expected_if_condition_true`
- Platform requiredness: `unspecified`
- Display if: Q7 == Yes
- Condition JSON: `{"==":["bdad6bcc-e161-4772-a877-8f2868088af3",1]}`
- Condition validation: `valid`
- Options: `[]`

### Q9: Do you use a wheelchair for most mobility outside of your home?

- Question ID: `af76168b-49b0-4cb5-deb4-2b6cc22e576f`
- Type: `radio_button`
- Structural role: `expected_if_condition_true`
- Platform requiredness: `unspecified`
- Display if: Q6 == Yes
- Condition JSON: `{"==":["7768a8ee-a86a-4a23-d151-e2eace80cd00",1]}`
- Condition validation: `valid`
- Options: `["No","Yes"]`

### Q10: Please estimate the month and year you started using a wheelchair for most mobility outside of your home.

- Question ID: `dc60e8b0-1d43-4381-f8c0-11c4335d956a`
- Type: `free_response`
- Structural role: `expected_if_condition_true`
- Platform requiredness: `unspecified`
- Display if: Q9 == Yes
- Condition JSON: `{"==":["af76168b-49b0-4cb5-deb4-2b6cc22e576f",1]}`
- Condition validation: `valid`
- Options: `[]`


---

## NFI-MND

- Type: `tracking_survey`
- Survey ID: `5o8McpJ5zPd9VeY08giWguE8`
- Mapping: `exact_content_match`
- Schedule: 168 days after Baseline at 9:00 AM; 336 days after Baseline at 9:00 AM; 0 days after Baseline at 9:00 AM
- Questions: 13 response, 1 informational, 0 conditional

### Q1: Please select how much you agree with the following statements based on how you have been feeling over the past two weeks

- Question ID: `0fd832d5-2b80-4ea8-a035-5378b7964a35`
- Type: `info_text_box`
- Structural role: `informational_not_answered`
- Platform requiredness: `unspecified`
- Options: `[]`

### Q2: Sometimes, I lose my body strength

- Question ID: `3449e110-62a9-4f90-d071-632618abdca5`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["Strongly Disagree","Disagree","Agree","Strongly Agree"]`

### Q3: I can feel exhausted for no reason

- Question ID: `83cec061-292b-47f5-a271-c594f7a8c666`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["Strongly Disagree","Disagree","Agree","Strongly Agree"]`

### Q4: My limbs can become very heavy

- Question ID: `6a64771f-ae99-40c0-bdc3-2506b46ff5b0`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["Strongly Disagree","Disagree","Agree","Strongly Agree"]`

### Q5: By the end of the day I'm shattered

- Question ID: `2b804049-d4f2-4cfc-eaf9-fd64d52551f3`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["Strongly Disagree","Disagree","Agree","Strongly Agree"]`

### Q6: My body can't keep up with what I want to do

- Question ID: `8de7121f-63e3-48a4-8945-b95d745626dc`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["Strongly Disagree","Disagree","Agree","Strongly Agree"]`

### Q7: I get a feeling like I’ve not slept for a couple of nights

- Question ID: `c5a59ff9-f9b2-456c-9d01-10b453d42ccf`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["Strongly Disagree","Disagree","Agree","Strongly Agree"]`

### Q8: The longer I do something, the more difficult it becomes

- Question ID: `e5782c6b-613d-4251-cf38-f99fa75ec70a`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["Strongly Disagree","Disagree","Agree","Strongly Agree"]`

### Q9: I can quickly feel as though I've no energy left to use

- Question ID: `4a6e3b8c-4ab6-4d2e-fe07-4dfc41da4a94`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["Strongly Disagree","Disagree","Agree","Strongly Agree"]`

### Q10: Sometimes, I really have to concentrate on what are usually simple things

- Question ID: `f27901f9-96fe-4b3a-f69f-f21b67ba05b5`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["Strongly Disagree","Disagree","Agree","Strongly Agree"]`

### Q11: I usually get tired on most days

- Question ID: `9221565d-b1dd-435f-a987-c6b644e528d2`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["Strongly Disagree","Disagree","Agree","Strongly Agree"]`

### Q12: My coordination gets worse as the day goes on

- Question ID: `dc145034-c662-4c04-dc47-600da449a29e`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["Strongly Disagree","Disagree","Agree","Strongly Agree"]`

### Q13: I can become weak even if I’ve not been doing anything

- Question ID: `eeb5421f-8e1b-4997-b530-4811933889b0`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["Strongly Disagree","Disagree","Agree","Strongly Agree"]`

### Q14: Sometimes, I have no option but to simply stop what I've been doing

- Question ID: `ccc15f26-b6c3-415c-b086-a2c8bd164cf3`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["Strongly Disagree","Disagree","Agree","Strongly Agree"]`


---

## DDK 1

- Type: `audio_survey`
- Survey ID: `rbkORDigMPEKJv0pNyYLQWjr`
- Mapping: `exact_content_match`
- Schedule: 21 days after Baseline at 9:00 AM; 49 days after Baseline at 9:00 AM; 77 days after Baseline at 9:00 AM; 105 days after Baseline at 9:00 AM; 133 days after Baseline at 9:00 AM; 161 days after Baseline at 9:00 AM; 189 days after Baseline at 9:00 AM; 217 days after Baseline at 9:00 AM; 245 days after Baseline at 9:00 AM; 273 days after Baseline at 9:00 AM; 301 days after Baseline at 9:00 AM; 329 days after Baseline at 9:00 AM; 357 days after Baseline at 9:00 AM; 0 days after Baseline at 9:00 AM
- Questions: 0 response, 0 informational, 0 conditional

### Q1: Please find as quiet a location as possible (TV off, etc.) and hold your device ~6-12 inches from your mouth, if possible. To start, press Record.  When you are finished, press Stop and then click Done. – Please repeat the syllable “puh” as fast and as accurately as you can until you run out of breath. Next, repeat the syllable “tuh” as fast and as accurately as you can until you run out of breath. Next, repeat the syllable “kuh” as fast and as accurately as you can until you run out of breath.

- Question ID: `audio-prompt`
- Type: `audio_prompt`
- Structural role: `audio_prompt_not_scored_as_question`
- Platform requiredness: `unspecified`
- Options: `[]`


---

## Baseline

- Type: `tracking_survey`
- Survey ID: `Hv2UrfeStUKOHcx93TCIPj62`
- Mapping: `exact_content_match`
- Schedule: 0 days after Baseline at 9:00 AM
- Questions: 25 response, 0 informational, 2 conditional

### Q1: What is your age?

- Question ID: `8321e7aa-93b6-4304-de2a-92df2dbc7ee4`
- Type: `free_response`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `[]`

### Q2: What is your sex?

- Question ID: `92524b76-ee50-4871-dac2-c0eb2c2a2e1a`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["Male","Female"]`

### Q3: What is your ethnicity?

- Question ID: `998edd03-246f-4c79-dfe6-f004b12cf830`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["Non-Hispanic or Latino","Hispanic or Latino","Unknown"]`

### Q4: What is your race?

- Question ID: `8b2093c2-1922-4219-f62a-b9e87b7e2f95`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["White","Black/African American","Asian","Native Hawaiian/Pacific Islander","American Indian/Alaska Native","Unknown/Not Reported"]`

### Q5: What was the date of your symptom onset (month/day/year)?

- Question ID: `f72f0c2e-2a72-4a0a-9475-f2f7558ea2b2`
- Type: `free_response`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `[]`

### Q6: What was the site of onset?

- Question ID: `cb87898e-11c8-4f9f-ace7-b3e86f1d15c2`
- Type: `checkbox`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["Bulbar (speech, swallowing)","Neck/Trunk","Arms","Legs","Breathing"]`

### Q7: What was the date of your diagnosis (month/day/year)?

- Question ID: `5429c24e-c71a-4ddd-94d8-840a4d37c83f`
- Type: `free_response`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `[]`

### Q8: Did a health professional ever tell you that you might have PLS or ALS (Lou Gehrig's disease)?

- Question ID: `8085d5a8-4486-408c-ea16-8e726c063b63`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["Yes","No"]`

### Q9: Were you clinically diagnoses with PLS?

- Question ID: `7e34d7b8-7b72-4faa-e077-f4b950b1082d`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["No","Yes"]`

### Q10: Were you clinically diagnosed with ALS?

- Question ID: `455a8c02-6ed5-4163-9122-3737423321b6`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["Yes","No"]`

### Q11: Have you been seen by a neurologist?

- Question ID: `e4b81201-f4cd-4765-e976-1e1156f2dc01`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["Yes","No"]`

### Q12: Have you tested positive for any of the following genes for ALS?

- Question ID: `31c6008f-e1b0-4962-a03f-e3ef91785090`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["SOD1","C9ORF72","Other"]`

### Q13: If "other", please specify:

- Question ID: `20892b41-e8f8-4591-8ab9-be7abeb75c1b`
- Type: `free_response`
- Structural role: `expected_if_condition_true`
- Platform requiredness: `unspecified`
- Display if: Q12 == Other
- Condition JSON: `{"==":["31c6008f-e1b0-4962-a03f-e3ef91785090",2]}`
- Condition validation: `valid`
- Options: `[]`

### Q14: Do you have any other conditions that limit your mobility?

- Question ID: `bf0a300c-cac2-4896-fa52-ce466f997752`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["No","Yes"]`

### Q15: If yes, please explain:

- Question ID: `81d9400d-42f6-4d79-8a3e-60ebea20511f`
- Type: `free_response`
- Structural role: `expected_if_condition_true`
- Platform requiredness: `unspecified`
- Display if: Q14 == Yes
- Condition JSON: `{"==":["bf0a300c-cac2-4896-fa52-ce466f997752",1]}`
- Condition validation: `valid`
- Options: `[]`

### Q16: Do you have a family history of any of the following neurological disorders?

- Question ID: `5251d024-2c65-4ec4-85c7-0bb347919a36`
- Type: `checkbox`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["ALS","Early on-set dementia (under 65)"]`

### Q17: How do you use your phone?

- Question ID: `1f8ad2e7-ad88-437c-98e2-c2fd7b1ee5b8`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["Independently","With help for some functions","Someone else uses my phone on my behalf","I do not use a phone, I am participating with a tablet"]`

### Q18: How often is your phone with you?

- Question ID: `684104a6-8271-40d1-bfd1-47340d94b5d1`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["Almost all of the time when I am awake","Most of the time","Some of the time","Very little"]`

### Q19: How do you carry your phone?

- Question ID: `f57b88ed-5934-494a-d2f3-0e7b09f4576b`
- Type: `checkbox`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["Pocket","Bag/purse","On a wheelchair","Do not carry phone","Someone else carries phone"]`

### Q20: What do you do with your phone when you are at home?

- Question ID: `c14aaee2-0dea-4f36-d38c-b0ce2219249a`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["I carry my phone with me most of the time","I leave it on a surface most of the time"]`

### Q21: When do you first use your phone in the morning?

- Question ID: `d6634f87-f3e1-4c6c-8dac-8826356a1b76`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["Immediately after I wake up","Within one hour after I wake up","2+ hours after I wake up"]`

### Q22: When do you last use your phone at night?

- Question ID: `5e25e5c8-450b-460c-c506-12315b28887f`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["Just before going to bed","About an hour before going to bed","More than 2 hours before going to bed"]`

### Q23: Do you use your phone as an alarm clock?

- Question ID: `537dca6d-fdb9-46bd-9aa4-c2a0bc964d11`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["Yes","Sometimes","No"]`

### Q24: How do you use your phone?

- Question ID: `83175065-ac69-455e-e412-3a4e59cb6f36`
- Type: `checkbox`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["Alarm clock","Text message","Telephone calls","Play music","Text to speech","Email","GPS","Search the internet","Social media","Games","Other"]`

### Q25: Do you use other smartphone related apps related to research?

- Question ID: `c43bfe8a-d3f9-4198-bb55-1de3f19f95a6`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["Yes","No"]`


---

## DDK 2

- Type: `audio_survey`
- Survey ID: `M8jpf9J0VXvmhVan7pKmfs9f`
- Mapping: `exact_content_match`
- Schedule: 21 days after Baseline at 9:00 AM; 49 days after Baseline at 9:00 AM; 77 days after Baseline at 9:00 AM; 105 days after Baseline at 9:00 AM; 133 days after Baseline at 9:00 AM; 161 days after Baseline at 9:00 AM; 189 days after Baseline at 9:00 AM; 217 days after Baseline at 9:00 AM; 245 days after Baseline at 9:00 AM; 273 days after Baseline at 9:00 AM; 301 days after Baseline at 9:00 AM; 329 days after Baseline at 9:00 AM; 357 days after Baseline at 9:00 AM; 0 days after Baseline at 9:00 AM
- Questions: 0 response, 0 informational, 0 conditional

### Q1: Please find as quiet a location as possible (TV off, etc.) and hold your device ~6-12 inches from your mouth, if possible. To start, press Record.  When you are finished, press Stop and then click Done. – Please repeat the syllables “puh-tuh-kuh” as quickly and accurately as you can until you run out of breath.

- Question ID: `audio-prompt`
- Type: `audio_prompt`
- Structural role: `audio_prompt_not_scored_as_question`
- Platform requiredness: `unspecified`
- Options: `[]`


---

## ROADS

- Type: `tracking_survey`
- Survey ID: `JDi4MtN5tMjzddPm7PHFpEkB`
- Mapping: `exact_content_match`
- Schedule: 14 days after Baseline at 9:00 AM; 42 days after Baseline at 9:00 AM; 70 days after Baseline at 9:00 AM; 98 days after Baseline at 9:00 AM; 126 days after Baseline at 9:00 AM; 154 days after Baseline at 9:00 AM; 182 days after Baseline at 9:00 AM; 210 days after Baseline at 9:00 AM; 238 days after Baseline at 9:00 AM; 266 days after Baseline at 9:00 AM; 294 days after Baseline at 9:00 AM; 322 days after Baseline at 9:00 AM; 350 days after Baseline at 9:00 AM; 0 days after Baseline at 9:00 AM
- Questions: 28 response, 1 informational, 0 conditional

### Q1: INSTRUCTIONS: This is a questionnaire about the relationship between your daily activities and your health. Your answers give information about how your ALS affects your daily and social activities and to what degree you are able to perform your usual activities.

If you are not sure about your ability to perform a task, you are still requested to mark an answer that comes as close as possible to your judged ability to complete such a task. All questions should be completed. You can only choose one answer for each question. If your situation fluctuates, your answer should be based on how you usually perform the task.

Please use the following guidelines for selecting your answer choice:

Normal: able to perform without difficulty- select this option if you perform the task as easily and as quickly as you did before you had ALS symptoms. This option indicates that you perform the task no differently now then you did before you had ALS symptoms.

Abnormal: able to perform, but with difficulty- select this option if you can still perform the task, but it is harder to perform now or takes more time or effort compared to before you had ALS symptoms. Also select this option if you perform a task with the assistance of a device or with the assistance of another person.

Unable to perform- select this option if you cannot perform the task.

- Question ID: `5eac0384-2aea-4efb-d4a8-4f8cc9f8bf69`
- Type: `info_text_box`
- Structural role: `informational_not_answered`
- Platform requiredness: `unspecified`
- Options: `[]`

### Q2: How well are you able to perform the following activity: Nod yes or no

- Question ID: `e7158be2-8c62-4a88-cf07-27e62c136110`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["Unable to perform","Abnormal: able to perform but with difficulty","Normal: able to perform without difficulty"]`

### Q3: How well are you able to perform the following activity: Ride in a car

- Question ID: `98e5cef0-467c-45b5-f79d-0dabbebc0567`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["Unable to perform","Abnormal: able to perform but with difficulty","Normal: able to perform without difficulty"]`

### Q4: How well are you able to perform the following activity: Eat soup

- Question ID: `bccb9344-6423-4800-d810-1d69e7d3b3c1`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["Unable to perform","Abnormal: able to perform but with difficulty","Normal: able to perform without difficulty"]`

### Q5: How well are you able to perform the following activity: Drink a milkshake or smoothie

- Question ID: `cdbf5a8e-5800-4ef0-c5d9-91d7ea90a25c`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["Unable to perform","Abnormal: able to perform but with difficulty","Normal: able to perform without difficulty"]`

### Q6: How well are you able to perform the following activity: Sit on a toilet

- Question ID: `ee2b8fdf-8fea-440a-9967-5e84bca74f58`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["Unable to perform","Abnormal: able to perform but with difficulty","Normal: able to perform without difficulty"]`

### Q7: How well are you able to perform the following activity: Swallow pills

- Question ID: `b7d7f6f5-cfe6-4a16-9509-59d998454bb6`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["Unable to perform","Abnormal: able to perform but with difficulty","Normal: able to perform without difficulty"]`

### Q8: How well are you able to perform the following activity: Blow out a candle

- Question ID: `95ca5e54-66c8-46fd-fec0-b1104c8087e3`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["Unable to perform","Abnormal: able to perform but with difficulty","Normal: able to perform without difficulty"]`

### Q9: How well are you able to perform the following activity: Eat dry food (eg. cornbread)

- Question ID: `fe6efd62-3bf2-4c8f-85a4-93e9f86d7fb1`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["Unable to perform","Abnormal: able to perform but with difficulty","Normal: able to perform without difficulty"]`

### Q10: How well are you able to perform the following activity: Speak on the phone

- Question ID: `3a0831dc-906c-4586-a8bc-7e7d5c5a2745`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["Unable to perform","Abnormal: able to perform but with difficulty","Normal: able to perform without difficulty"]`

### Q11: How well are you able to perform the following activity: Drink out of a glass

- Question ID: `f6fab7db-1416-4c06-f362-32d73d7c78d3`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["Unable to perform","Abnormal: able to perform but with difficulty","Normal: able to perform without difficulty"]`

### Q12: How well are you able to perform the following activity: Eat a large meal

- Question ID: `9c374e85-025e-4f9b-c1a2-42e328197a1f`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["Unable to perform","Abnormal: able to perform but with difficulty","Normal: able to perform without difficulty"]`

### Q13: How well are you able to perform the following activity: Sign your name on paper

- Question ID: `69fbd64b-06f3-4651-c12a-2a8288a2130d`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["Unable to perform","Abnormal: able to perform but with difficulty","Normal: able to perform without difficulty"]`

### Q14: How well are you able to perform the following activity: Get into bed

- Question ID: `b5569fa5-483b-4723-f29b-33eba428a984`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["Unable to perform","Abnormal: able to perform but with difficulty","Normal: able to perform without difficulty"]`

### Q15: How well are you able to perform the following activity: Roll over in bed

- Question ID: `838aaf9e-38a1-47b4-858c-d0d5347b5e5f`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["Unable to perform","Abnormal: able to perform but with difficulty","Normal: able to perform without difficulty"]`

### Q16: How well are you able to perform the following activity: Take a shower

- Question ID: `b62168ea-7c87-4036-afb5-f9b69eee1035`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["Unable to perform","Abnormal: able to perform but with difficulty","Normal: able to perform without difficulty"]`

### Q17: How well are you able to perform the following activity: Use a knife and fork

- Question ID: `a2a6d4ac-63b7-4db9-ffc4-47752483096d`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["Unable to perform","Abnormal: able to perform but with difficulty","Normal: able to perform without difficulty"]`

### Q18: How well are you able to perform the following activity: Walk around your home

- Question ID: `87dbeebe-8638-4cc9-9aa1-a02a428b642a`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["Unable to perform","Abnormal: able to perform but with difficulty","Normal: able to perform without difficulty"]`

### Q19: How well are you able to perform the following activity: Move a chair

- Question ID: `c77d5821-29cd-4786-cb0b-a54b8b33a3ad`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["Unable to perform","Abnormal: able to perform but with difficulty","Normal: able to perform without difficulty"]`

### Q20: How well are you able to perform the following activity: Speak in a loud room

- Question ID: `6f742035-d87b-42ce-8ab6-c0d77d617f7e`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["Unable to perform","Abnormal: able to perform but with difficulty","Normal: able to perform without difficulty"]`

### Q21: How well are you able to perform the following activity: Speak for hours

- Question ID: `66924479-7ee4-48ff-f298-3094f643299f`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["Unable to perform","Abnormal: able to perform but with difficulty","Normal: able to perform without difficulty"]`

### Q22: How well are you able to perform the following activity: Clip nails

- Question ID: `1545701b-6f32-409b-f049-ff563a3d63bc`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["Unable to perform","Abnormal: able to perform but with difficulty","Normal: able to perform without difficulty"]`

### Q23: How well are you able to perform the following activity: walk up 1 (one) flight of stairs

- Question ID: `24c791d3-00ba-4e5f-ea28-e8d04537ad62`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["Unable to perform","Abnormal: able to perform but with difficulty","Normal: able to perform without difficulty"]`

### Q24: How well are you able to perform the following activity: Walk up a hill

- Question ID: `d9dcc9f9-77c8-4359-f3ac-72fd312d08cf`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["Unable to perform","Abnormal: able to perform but with difficulty","Normal: able to perform without difficulty"]`

### Q25: How well are you able to perform the following activity: Climb a stepstool

- Question ID: `56918c83-0bd3-47e9-b9e7-771d28f08bba`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["Unable to perform","Abnormal: able to perform but with difficulty","Normal: able to perform without difficulty"]`

### Q26: How well are you able to perform the following activity: Get up from the floor

- Question ID: `1bfcff81-d909-4427-b8e9-c26360bcab16`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["Unable to perform","Abnormal: able to perform but with difficulty","Normal: able to perform without difficulty"]`

### Q27: How well are you able to perform the following activity: Carry an object going downstairs

- Question ID: `cf344516-cadc-4982-da97-aed0e7b541d0`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["Unable to perform","Abnormal: able to perform but with difficulty","Normal: able to perform without difficulty"]`

### Q28: How well are you able to perform the following activity: Stand for hours

- Question ID: `a4fd9d13-9632-441d-a0b5-6e87da9996e3`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["Unable to perform","Abnormal: able to perform but with difficulty","Normal: able to perform without difficulty"]`

### Q29: How well are you able to perform the following activity: Get heavy objects off a high shelf

- Question ID: `29ef0ea2-9044-4512-95bf-9c0386cb9060`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["Unable to perform","Abnormal: able to perform but with difficulty","Normal: able to perform without difficulty"]`


---

## CPIB

- Type: `tracking_survey`
- Survey ID: `f2yTo14DalS0mmSeaTvIOsbM`
- Mapping: `exact_content_match`
- Schedule: 42 days after Baseline at 9:00 AM; 84 days after Baseline at 9:00 AM; 126 days after Baseline at 9:00 AM; 168 days after Baseline at 9:00 AM; 210 days after Baseline at 9:00 AM; 252 days after Baseline at 9:00 AM; 294 days after Baseline at 9:00 AM; 336 days after Baseline at 9:00 AM; 0 days after Baseline at 9:00 AM
- Questions: 10 response, 1 informational, 0 conditional

### Q1: Instructions: 
The following questions describe a variety of situations in which you might need to speak to others. For each question, please mark how much your condition interferes with your participation in that situation. By “condition” we mean ALL issues that may affect how you communicate in these situations including speech conditions, any other health conditions, or features of the environment. If your speech varies, think about an AVERAGE day for your speech – not your best or your worst days.

- Question ID: `72242b94-e271-47a5-d715-00f6d165ed18`
- Type: `info_text_box`
- Structural role: `informational_not_answered`
- Platform requiredness: `unspecified`
- Options: `[]`

### Q2: Does your condition interfere with talking with people you know?

- Question ID: `01570221-d191-45b1-bcfc-e0c52e203a2d`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["Very much","Quite a bit","A little","Not at all"]`

### Q3: Does your condition interfere with communicating when you need to say something quickly?

- Question ID: `f05a35ed-d7ad-4e76-e31f-ffa55b16156e`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["Very much","Quite a bit","A little","Not at all"]`

### Q4: Does your condition interfere with talking with people you do NOT know?

- Question ID: `1851bfdf-b5f6-43b8-a7f6-21864913d3ad`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["Very much","Quite a bit","A little","Not at all"]`

### Q5: Does your condition interfere with communicating when you are out in your community (e.g., errands, appointments)?

- Question ID: `5a22ca75-d91d-4bc6-b71e-10337188accc`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["Very much","Quite a bit","A little","Not at all"]`

### Q6: Does your condition interfere with asking questions in a conversation?

- Question ID: `02a0319b-abef-4778-bffb-995c0e1b83c1`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["Very much","Quite a bit","A little","Not at all"]`

### Q7: Does your condition interfere with communicating in a small group of people?

- Question ID: `b48f1327-7c30-4f8e-9555-32b0824f01de`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["Very much","Quite a bit","A little","Not at all"]`

### Q8: Does your condition interfere with having a long conversation with someone you know about a book, movie, show or sports event?

- Question ID: `f699acaf-30df-402d-b9fa-00ebc2f57fb8`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["Very much","Quite a bit","A little","Not at all"]`

### Q9: Does your condition interfere with giving someone DETAILED information?

- Question ID: `b6e04fa1-baae-47b3-d141-6b80f28e615c`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["Very much","Quite a bit","A little","Not at all"]`

### Q10: Does your condition interfere with getting your turn in a fast-moving conversation?

- Question ID: `3ee14b1c-7ba7-4870-ad9f-a488dc4b73a0`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["Very much","Quite a bit","A little","Not at all"]`

### Q11: Does your condition interfere with trying to persuade a friend or family member to see a different point of view?

- Question ID: `34090b74-993f-4d16-8371-36700eb65b03`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["Very much","Quite a bit","A little","Not at all"]`


---

## Key Events  - Respiratory

- Type: `tracking_survey`
- Survey ID: `ZkRWvnlgQdYJm5VrfamYV3nb`
- Mapping: `exact_content_match`
- Schedule: 0 days after Baseline at 9:00 AM
- Questions: 8 response, 1 informational, 6 conditional

### Q1: Please answer the following questions about your breathing

- Question ID: `aa0d7d66-2955-4843-9c93-18f2eeefb2c3`
- Type: `info_text_box`
- Structural role: `informational_not_answered`
- Platform requiredness: `unspecified`
- Options: `[]`

### Q2: Do you have a BiPAP breathing machine?

- Question ID: `089ad5b7-0042-42c5-dc81-516527d1774b`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["No","Yes"]`

### Q3: If yes, please estimate the month and year you received this machine.

- Question ID: `cda2d9d9-992c-48f8-ce43-47d146958539`
- Type: `free_response`
- Structural role: `expected_if_condition_true`
- Platform requiredness: `unspecified`
- Display if: Q2 == Yes
- Condition JSON: `{"==":["089ad5b7-0042-42c5-dc81-516527d1774b",1]}`
- Condition validation: `valid`
- Options: `[]`

### Q4: Do you require use of the BiPAP machine most of the time when you are lying down?

- Question ID: `29a08e1a-1aa6-4de0-cbc3-d4a5b5743e64`
- Type: `radio_button`
- Structural role: `expected_if_condition_true`
- Platform requiredness: `unspecified`
- Display if: Q2 == Yes
- Condition JSON: `{"==":["089ad5b7-0042-42c5-dc81-516527d1774b",1]}`
- Condition validation: `valid`
- Options: `["No","Yes"]`

### Q5: Please estimate the month and year you first started requiring use of the BiPAP machine most of the time when you are lying down.

- Question ID: `1e007951-3311-4ed5-ce3d-b37175c5c89d`
- Type: `free_response`
- Structural role: `expected_if_condition_true`
- Platform requiredness: `unspecified`
- Display if: Q4 == Yes
- Condition JSON: `{"==":["29a08e1a-1aa6-4de0-cbc3-d4a5b5743e64",1]}`
- Condition validation: `valid`
- Options: `[]`

### Q6: Do you require use of the BiPAP machine most of the time throughout the day?

- Question ID: `60566456-a582-4c0c-8791-5633fc44b622`
- Type: `radio_button`
- Structural role: `expected_if_condition_true`
- Platform requiredness: `unspecified`
- Display if: Q2 == Yes
- Condition JSON: `{"==":["089ad5b7-0042-42c5-dc81-516527d1774b",1]}`
- Condition validation: `valid`
- Options: `["No","Yes"]`

### Q7: Please estimate the month and year you first started requiring use of the BiPAP machine most of the time throughout the day.

- Question ID: `2380e121-ecf4-47bc-940b-eaf15d955ebd`
- Type: `free_response`
- Structural role: `expected_if_condition_true`
- Platform requiredness: `unspecified`
- Display if: Q6 == Yes
- Condition JSON: `{"==":["60566456-a582-4c0c-8791-5633fc44b622",1]}`
- Condition validation: `valid`
- Options: `[]`

### Q8: Do you have a tracheostomy?

- Question ID: `c7979fd5-d68b-4d34-b056-3c278d0e34f2`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["No","Yes"]`

### Q9: Please enter the date you received the tracheostomy.

- Question ID: `1e4898fa-0da1-40f5-86ca-d447c96ab8f7`
- Type: `free_response`
- Structural role: `expected_if_condition_true`
- Platform requiredness: `unspecified`
- Display if: Q8 == Yes
- Condition JSON: `{"==":["c7979fd5-d68b-4d34-b056-3c278d0e34f2",1]}`
- Condition validation: `valid`
- Options: `[]`


---

## Key Events - Motor

- Type: `tracking_survey`
- Survey ID: `aG3zO2kcaPbaJcUVWfIhR3Lk`
- Mapping: `exact_content_match`
- Schedule: 0 days after Baseline at 9:00 AM
- Questions: 8 response, 1 informational, 4 conditional

### Q1: Please answer the following questions about your arm and leg movement

- Question ID: `89d0857b-85e1-4055-e998-f27f690672fb`
- Type: `info_text_box`
- Structural role: `informational_not_answered`
- Platform requiredness: `unspecified`
- Options: `[]`

### Q2: Do you use your hands to operate your phone most of the time (as opposed to voice controls or other means)?

- Question ID: `e88f5b91-1b88-48c8-816c-5f4719f645d8`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["No","Yes"]`

### Q3: If no, please estimate the month and year you stopped using your hands to operate your phone most of the time.

- Question ID: `d9552399-9892-4adf-f685-6119b5638f7a`
- Type: `free_response`
- Structural role: `expected_if_condition_true`
- Platform requiredness: `unspecified`
- Display if: Q2 == No
- Condition JSON: `{"==":["e88f5b91-1b88-48c8-816c-5f4719f645d8",0]}`
- Condition validation: `valid`
- Options: `[]`

### Q4: Do you require assistance from another person to bring food and drink to your mouth most of the time?

- Question ID: `fa9b0956-0ba1-430c-9fb6-cac74b0655e7`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["No","Yes"]`

### Q5: If yes, please estimate the month and year you started requiring assistance most of the time to bring food/drink to your mouth.

- Question ID: `07a92773-e18f-4458-c0d0-55fdc894d8b8`
- Type: `free_response`
- Structural role: `expected_if_condition_true`
- Platform requiredness: `unspecified`
- Display if: Q4 == Yes
- Condition JSON: `{"==":["fa9b0956-0ba1-430c-9fb6-cac74b0655e7",1]}`
- Condition validation: `valid`
- Options: `[]`

### Q6: Do you use a wheelchair for most mobility within your home?

- Question ID: `d5071330-9db8-4c7d-d66a-2f26b987c9a5`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["No","Yes"]`

### Q7: If yes, please estimate the month and year you started using a wheelchair for most mobility within your home.

- Question ID: `556536f4-f0a3-4548-cfc6-2451eeda5430`
- Type: `free_response`
- Structural role: `expected_if_condition_true`
- Platform requiredness: `unspecified`
- Display if: Q6 == Yes
- Condition JSON: `{"==":["d5071330-9db8-4c7d-d66a-2f26b987c9a5",1]}`
- Condition validation: `valid`
- Options: `[]`

### Q8: Do you use a wheelchair for most mobility outside of your home?

- Question ID: `d7b05e82-200c-40ce-d9af-8afd6ffb5fc7`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["No","Yes"]`

### Q9: If yes, please estimate the month and year you started using a wheelchair for most mobility outside of your home.

- Question ID: `94eca20d-3575-4303-d98c-8c8bdf19d405`
- Type: `free_response`
- Structural role: `expected_if_condition_true`
- Platform requiredness: `unspecified`
- Display if: Q8 == Yes
- Condition JSON: `{"==":["d7b05e82-200c-40ce-d9af-8afd6ffb5fc7",1]}`
- Condition validation: `valid`
- Options: `[]`


---

## ALSFRS-R

- Type: `tracking_survey`
- Survey ID: `Q1t0zpGcvjT4Y3XzTOfUZTjV`
- Mapping: `exact_content_match`
- Schedule: 7 days after Baseline at 9:00 AM; 35 days after Baseline at 9:00 AM; 63 days after Baseline at 9:00 AM; 91 days after Baseline at 9:00 AM; 119 days after Baseline at 9:00 AM; 147 days after Baseline at 9:00 AM; 175 days after Baseline at 9:00 AM; 203 days after Baseline at 9:00 AM; 231 days after Baseline at 9:00 AM; 259 days after Baseline at 9:00 AM; 287 days after Baseline at 9:00 AM; 315 days after Baseline at 9:00 AM; 343 days after Baseline at 9:00 AM; 0 days after Baseline at 9:00 AM
- Questions: 14 response, 1 informational, 2 conditional

### Q1: To complete the following ALSFRS-R, please select the choice that best represents your current abilities in each category.

- Question ID: `3a006b5c-8112-4595-9402-0ba16d5ffba2`
- Type: `info_text_box`
- Structural role: `informational_not_answered`
- Platform requiredness: `unspecified`
- Options: `[]`

### Q2: Speech

- Question ID: `3f610689-5a1b-4312-acdf-3cf674bfdb84`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["Normal speech processes","Detectable speech disturbances","Intelligible with repeating","Speech combined with non-vocal communication","Loss of useful speech"]`

### Q3: Salivation

- Question ID: `e137e172-2fcd-4f93-c343-f864ba40addf`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["Normal","Slight but definite excess of saliva in mouth; may have night time drooling","Moderately excessive saliva; may have minimal drooling","Marked excess of saliva with some drooling","Marked drooling, requires constant tissue"]`

### Q4: Swallowing

- Question ID: `2ad0f5b8-23f2-4134-994e-e87f35adedf0`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["Normal eating habits","Early eating problems; occasional choking","Dietary consistency changes","Needs supplemental tube feedings","NPO; exclusively parenteral or enteral feedings"]`

### Q5: Handwriting

- Question ID: `990fe6fc-597e-4384-9707-a34480b9ff35`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["Normal","Slow or sloppy, but no help needed","Not all words are legible","No words legible but can still grip pen","Unable to grip pen"]`

### Q6: Do you have a g-tube or feeding tube that you use for 50% or more of your daily nutrition?

- Question ID: `ea1cf865-4b5d-43c7-a4c2-d7b1472cda5c`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["No","Yes"]`

### Q7: Cutting food and handling utensils

- Question ID: `42d7b79c-4792-4724-a3b7-b9b768f13a0f`
- Type: `radio_button`
- Structural role: `expected_if_condition_true`
- Platform requiredness: `unspecified`
- Display if: Q6 == No
- Condition JSON: `{"==":["ea1cf865-4b5d-43c7-a4c2-d7b1472cda5c",0]}`
- Condition validation: `valid`
- Options: `["Normal","Somewhat slow and clumsy, but no help needed","Can cut most foods; some help needed","Food must be cut my someone but can feed self","Needs to be fed"]`

### Q8: Cutting food and handling utensils/g-tube

- Question ID: `587cf99d-33bb-450a-9671-ac184f3fc9c4`
- Type: `radio_button`
- Structural role: `expected_if_condition_true`
- Platform requiredness: `unspecified`
- Display if: Q6 == Yes
- Condition JSON: `{"==":["ea1cf865-4b5d-43c7-a4c2-d7b1472cda5c",1]}`
- Condition validation: `valid`
- Options: `["Normal","Clumsy but able to perform all manipulations","Some help needed with closures and fasteners","Provides minimal assistance to caregiver","Unable to perform any aspect of task"]`

### Q9: Dressing and Hygiene

- Question ID: `a6e7fc0b-fc77-4b06-c01d-d9c43b7f45f7`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["Normal Function","Independent; self-care with effort or decreased efficiency","Intermittent assistance or substitute methods","Needs attendant for self-care","Total dependence"]`

### Q10: Turning in bed and adjusting bedclothes

- Question ID: `2f8616ec-fca0-4e69-d457-79e2a5bc1585`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["Normal function","Somewhat slow and clumsy but no help needed","Can turn alone, or adjust sheets, with great difficulty; no  help needed","Can initiate but not turn or adjust sheets alone","Helpless"]`

### Q11: Walking

- Question ID: `7206fbe8-52dd-409a-d135-1162eabc9f74`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["Normal","Early ambulation difficulties","Walks with assistance including AFO, cane walker, caregiver","Non ambulatory functional movement only","No purposeful leg movement"]`

### Q12: Climbing Stairs

- Question ID: `8e26e6e7-3bbf-45e9-9762-6cdfda335f05`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["Normal","Slow","Mild unsteadiness or fatigue; but does not need assistance","Needs assistance ","Cannot do"]`

### Q13: Dyspnea (shortness of breath)

- Question ID: `88c4d271-40f7-4fb5-fb2a-15bf601c0956`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["None","Occurs when walking","Occurs with one or more of the following: eating, bathing, dressing","Occurs at rest either sitting or lying","Significant difficulty; considering mechanical support"]`

### Q14: Orthopnea (shortness of breath when lying flat)

- Question ID: `18889087-d590-49e4-95af-8a1ef46df742`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["None","Some difficulty sleeping due to shortness of breath; does not routinely use more than two pillows","Needs extra pillows to sleep (+2)","Can only sleep sitting up","Unable to sleep without mechanical assistance"]`

### Q15: Respiratory insufficiency

- Question ID: `33b3f3a1-814e-4403-b2cd-cd380e7df299`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["None","Intermittent use of BiPAP","Continuous use of BiPAP during the night","Continuous use of BiPAP during day and night","Invasive mechanical ventilation by intubation or  tracheostomy"]`


---

## ADI-12

- Type: `tracking_survey`
- Survey ID: `QjJ2KjHj2hRIfq6KZO8dk07q`
- Mapping: `exact_content_match`
- Schedule: 105 days after Baseline at 9:00 AM; 210 days after Baseline at 9:00 AM; 315 days after Baseline at 9:00 AM; 0 days after Baseline at 9:00 AM
- Questions: 12 response, 1 informational, 0 conditional

### Q1: This questionnaire consists of 12 statements with 4 possible answers: ‘I fully agree’, ‘I agree’, ‘I don't agree’ and ‘I do not agree at all’. Please read every statement precisely and think about to what extent the statement is applicable to you in the last two weeks including today.

- Question ID: `f051dd0d-b0fa-4091-f871-8776f2510785`
- Type: `info_text_box`
- Structural role: `informational_not_answered`
- Platform requiredness: `unspecified`
- Options: `[]`

### Q2: I am happy and I smile often.

- Question ID: `03067f8e-1576-4930-8200-f867391fd0b2`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["I fully agree","I agree","I don’t agree","I do not agree at all"]`

### Q3: I can appreciate life despite my circumstances.

- Question ID: `8b5d9be5-de23-48ee-aed0-22771cf1f7db`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["I fully agree","I agree","I don’t agree","I do not agree at all"]`

### Q4: I can get away from it all and I am often relaxed.

- Question ID: `cde10064-12f2-49b2-8757-59bd3ad66a25`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["I fully agree","I agree","I don’t agree","I do not agree at all"]`

### Q5: I feel alive and vital.

- Question ID: `2cdd63be-f1b3-40a1-8d93-0ad7f0a1f4bf`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["I fully agree","I agree","I don’t agree","I do not agree at all"]`

### Q6: More often than not I am sad.

- Question ID: `0a4bb291-b7eb-4dc0-cc9b-4d30cd43b85e`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["I fully agree","I agree","I don’t agree","I do not agree at all"]`

### Q7: I have lost all interest in family and friends.

- Question ID: `102164f0-09bb-42fe-f4eb-0f4c27d81d15`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["I fully agree","I agree","I don’t agree","I do not agree at all"]`

### Q8: Most often I feel empty.

- Question ID: `62c95ff3-aab8-4d56-c3c3-04ada13cee17`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["I fully agree","I agree","I don’t agree","I do not agree at all"]`

### Q9: There is nothing that I look forward to or that I can enjoy

- Question ID: `5510ca97-f6fd-4a4c-fec4-9b71563378b8`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["I fully agree","I agree","I don’t agree","I do not agree at all"]`

### Q10: I often feel lost and abandoned and don't know how to carry on.

- Question ID: `6eb3f11f-e25f-4422-91cb-9b51c9c53e96`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["I fully agree","I agree","I don’t agree","I do not agree at all"]`

### Q11: I look forward to every new day.

- Question ID: `2bffabda-0b0b-4b1f-de36-92863cd2fb3a`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["I fully agree","I agree","I don’t agree","I do not agree at all"]`

### Q12: I often wish I were dead.

- Question ID: `46c6927b-c2fd-4c0c-9322-cbb36b25fada`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["I fully agree","I agree","I don’t agree","I do not agree at all"]`

### Q13: I feel like I have lost all of my energy.

- Question ID: `aa0d46db-af10-402c-9574-5b8f727aac2a`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["I fully agree","I agree","I don’t agree","I do not agree at all"]`


---

## Key Events Follow Up - Bulbar

- Type: `tracking_survey`
- Survey ID: `bcFG1UiHGEY1KquF7ldgWxm5`
- Mapping: `exact_content_match`
- Schedule: No explicit schedule
- Questions: 6 response, 0 informational, 5 conditional

### Q1: Have you had any significant changes in your weight, use of communication devices, and/or use of a feeding tube in the past 3 months?

- Question ID: `34e60bcb-0477-4182-85f0-f7106659c637`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["No","Yes"]`

### Q2: Have you lost more than 10lbs in the last month?

- Question ID: `b2ed0570-cdb8-4610-8e71-73237b900e82`
- Type: `radio_button`
- Structural role: `expected_if_condition_true`
- Platform requiredness: `unspecified`
- Display if: Q1 == Yes
- Condition JSON: `{"==":["34e60bcb-0477-4182-85f0-f7106659c637",1]}`
- Condition validation: `valid`
- Options: `["No","Yes"]`

### Q3: Do you have a feeding tube?

- Question ID: `3667dc7c-d302-4bc2-b020-c8d1e0cdf381`
- Type: `radio_button`
- Structural role: `expected_if_condition_true`
- Platform requiredness: `unspecified`
- Display if: Q1 == Yes
- Condition JSON: `{"==":["34e60bcb-0477-4182-85f0-f7106659c637",1]}`
- Condition validation: `valid`
- Options: `["No","Yes"]`

### Q4: What date did you receive your feeding tube?

- Question ID: `b4f7b4eb-b0f7-410f-84e8-847fc8348a23`
- Type: `free_response`
- Structural role: `expected_if_condition_true`
- Platform requiredness: `unspecified`
- Display if: Q3 == Yes
- Condition JSON: `{"==":["3667dc7c-d302-4bc2-b020-c8d1e0cdf381",1]}`
- Condition validation: `valid`
- Options: `[]`

### Q5: Do you require use of a communication device in most day-to-day conversations?

- Question ID: `ddaeb7ef-2a8f-45aa-98c4-03e5ffc6a100`
- Type: `radio_button`
- Structural role: `expected_if_condition_true`
- Platform requiredness: `unspecified`
- Display if: Q1 == Yes
- Condition JSON: `{"==":["34e60bcb-0477-4182-85f0-f7106659c637",1]}`
- Condition validation: `valid`
- Options: `["No","Yes"]`

### Q6: Please estimate the month and year that you first begin requiring the use of a communication device in most day-to-day conversations

- Question ID: `c9b139ac-b045-432e-b805-4b04a52e6de0`
- Type: `free_response`
- Structural role: `expected_if_condition_true`
- Platform requiredness: `unspecified`
- Display if: Q5 == Yes
- Condition JSON: `{"==":["ddaeb7ef-2a8f-45aa-98c4-03e5ffc6a100",1]}`
- Condition validation: `valid`
- Options: `[]`


---

## Key Events - Bulbar

- Type: `tracking_survey`
- Survey ID: `j1cdydDGQbiZY5K3fJkkdb2W`
- Mapping: `exact_content_match`
- Schedule: 0 days after Baseline at 9:00 AM
- Questions: 5 response, 1 informational, 2 conditional

### Q1: Please answer the following questions about your speaking and eating abilities

- Question ID: `8baf0440-aa6a-48ab-97bf-465cceeea70f`
- Type: `info_text_box`
- Structural role: `informational_not_answered`
- Platform requiredness: `unspecified`
- Options: `[]`

### Q2: Have you lost more than 10lbs in the last month?

- Question ID: `45f6167f-5b25-4b89-cc92-290796baf83d`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["No","Yes"]`

### Q3: Do you have a feeding tube?

- Question ID: `6088d2b4-2b2e-4cc5-8ce8-47d08114a315`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["No","Yes"]`

### Q4: If yes, what was the date that you received the feeding tube?

- Question ID: `8f19c1c7-bfd7-4d3a-ab6b-953110fcb17f`
- Type: `free_response`
- Structural role: `expected_if_condition_true`
- Platform requiredness: `unspecified`
- Display if: Q3 == Yes
- Condition JSON: `{"==":["6088d2b4-2b2e-4cc5-8ce8-47d08114a315",1]}`
- Condition validation: `valid`
- Options: `[]`

### Q5: Do you require use of a communication device in most day-to-day conversations?

- Question ID: `50f37698-2525-475a-b62e-469479abf199`
- Type: `radio_button`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `unspecified`
- Options: `["No","Yes"]`

### Q6: If yes, please estimate the month and year that you first began requiring use of a communication device in most day-to-day conversations.

- Question ID: `82969729-5a02-4e2b-d142-b5217a63b51e`
- Type: `free_response`
- Structural role: `expected_if_condition_true`
- Platform requiredness: `unspecified`
- Display if: Q5 == Yes
- Condition JSON: `{"==":["50f37698-2525-475a-b62e-469479abf199",1]}`
- Condition validation: `valid`
- Options: `[]`


---

## Cough

- Type: `audio_survey`
- Survey ID: `1XWTf21WeFP4ZBjzL6t4shGW`
- Mapping: `exact_content_match`
- Schedule: 28 days after Baseline at 9:00 AM; 56 days after Baseline at 9:00 AM; 84 days after Baseline at 9:00 AM; 112 days after Baseline at 9:00 AM; 140 days after Baseline at 9:00 AM; 168 days after Baseline at 9:00 AM; 196 days after Baseline at 9:00 AM; 224 days after Baseline at 9:00 AM; 252 days after Baseline at 9:00 AM; 280 days after Baseline at 9:00 AM; 308 days after Baseline at 9:00 AM; 336 days after Baseline at 9:00 AM; 364 days after Baseline at 9:00 AM; 0 days after Baseline at 9:00 AM
- Questions: 0 response, 0 informational, 0 conditional

### Q1: Please find as quiet a location as possible (TV off, etc.) and hold your device ~6-12 inches from your mouth, if possible. Record yourself coughing for about 2-3 seconds. To start, press Record. When you are finished, press Stop and then click Done.

- Question ID: `audio-prompt`
- Type: `audio_prompt`
- Structural role: `audio_prompt_not_scored_as_question`
- Platform requiredness: `unspecified`
- Options: `[]`


---

## Sustained Phonation

- Type: `audio_survey`
- Survey ID: `eIA3NIw1glKEdQCNQvF1NkFt`
- Mapping: `exact_content_match`
- Schedule: 7 days after Baseline at 9:00 AM; 35 days after Baseline at 9:00 AM; 63 days after Baseline at 9:00 AM; 91 days after Baseline at 9:00 AM; 119 days after Baseline at 9:00 AM; 147 days after Baseline at 9:00 AM; 175 days after Baseline at 9:00 AM; 203 days after Baseline at 9:00 AM; 231 days after Baseline at 9:00 AM; 259 days after Baseline at 9:00 AM; 287 days after Baseline at 9:00 AM; 315 days after Baseline at 9:00 AM; 343 days after Baseline at 9:00 AM; 0 days after Baseline at 9:00 AM
- Questions: 0 response, 0 informational, 0 conditional

### Q1: Please find as quiet a location as possible (TV off, etc.) and hold your device ~6-12 inches from your mouth, if possible. Take a deep breath and say “ahhhhhhh” for as long as you can until you run out of breath.  To start, press Record.  When you are finished, press Stop and then click Done.

- Question ID: `audio-prompt`
- Type: `audio_prompt`
- Structural role: `audio_prompt_not_scored_as_question`
- Platform requiredness: `unspecified`
- Options: `[]`


---

## UCLA Loneliness Scale

- Type: `tracking_survey`
- Survey ID: `2SwAsn8HHZDgrm0ndmgcMZJX`
- Mapping: `exact_content_match`
- Schedule: absolute 2023-10-06 10:30 AM; 147 days after Baseline at 10:30 AM; 294 days after Baseline at 10:30 AM; 0 days after Baseline at 11:00 AM
- Questions: 20 response, 1 informational, 0 conditional

### Q1: Indicate how often each of the statements below is descriptive of you.

- Question ID: `66897e2e-3891-4fab-a4f1-fd4cb1961612`
- Type: `info_text_box`
- Structural role: `informational_not_answered`
- Platform requiredness: `explicit_optional`
- Options: `[]`

### Q2: How often do you feel that you are "in tune" with the people around you?

- Question ID: `7eb2a8c8-a45e-4f17-bd0f-45cb45d0a6c6`
- Type: `checkbox`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `explicit_optional`
- Options: `["(1) Often","(2) Sometimes","(3) Rarely","(4) Never"]`

### Q3: How often do you feel that you lack companionship?

- Question ID: `d6282ecd-777f-496d-e6d6-317b3ee1f590`
- Type: `checkbox`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `explicit_optional`
- Options: `["(1) Never","(2) Rarely","(3) Sometimes","(4) Often"]`

### Q4: How often do you feel that there is no one you can turn to?

- Question ID: `dae4c149-c71a-46a9-99fb-a62bf95797bf`
- Type: `checkbox`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `explicit_optional`
- Options: `["(1) Never","(2) Rarely","(3) Sometimes","(4) Often"]`

### Q5: How often do you feel alone?

- Question ID: `943065a1-66f7-49aa-8bd7-a15789655a6e`
- Type: `checkbox`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `explicit_optional`
- Options: `["(1) Never","(2) Rarely","(3) Sometimes","(4) Often"]`

### Q6: How often do you feel part of a group of friends?

- Question ID: `525c559f-29d3-4243-ea2c-427b2064e501`
- Type: `checkbox`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `explicit_optional`
- Options: `["(1) Often","(2) Sometimes","(3) Rarely","(4) Never"]`

### Q7: How often do you feel that you have a lot in common with the people around you?

- Question ID: `0e1ca65d-4342-4016-841c-22c43cddda55`
- Type: `checkbox`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `explicit_optional`
- Options: `["(1) Often","(2) Sometimes","(3) Rarely","(4) Never"]`

### Q8: How often do you feel that you are no longer close to anyone?

- Question ID: `9962725d-e88c-438d-ff35-d3276f4c2922`
- Type: `checkbox`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `explicit_optional`
- Options: `["(1) Never","(2) Rarely","(3) Sometimes","(4) Often"]`

### Q9: How often do you feel that your interests and ideas are not shared by those around you?

- Question ID: `091b8852-913e-4c92-cd87-8b027bbe9456`
- Type: `checkbox`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `explicit_optional`
- Options: `["(1) Never","(2) Rarely","(3) Sometimes","(4) Often"]`

### Q10: How often do you feel outgoing and friendly?

- Question ID: `457fb383-a1e5-4e14-ce34-5846c573abc8`
- Type: `checkbox`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `explicit_optional`
- Options: `["(1) Often","(2) Sometimes","(3) Rarely","(4) Never"]`

### Q11: How often do you feel close to people?

- Question ID: `ca246b3f-4be6-445c-b48b-a75f73e27b76`
- Type: `checkbox`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `explicit_optional`
- Options: `["(1) Often","(2) Sometimes","(3) Rarely","(4) Never"]`

### Q12: How often do you feel left out?

- Question ID: `b9568b11-ce1a-4c41-eac5-490b22b40f17`
- Type: `checkbox`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `explicit_optional`
- Options: `["(1) Never","(2) Rarely","(3) Sometimes","(4) Often"]`

### Q13: How often do you feel that your relationships with others are not meaningful?

- Question ID: `97d96c8f-25a9-4008-ac65-98c6fe183f0c`
- Type: `checkbox`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `explicit_optional`
- Options: `["(1) Never","(2) Rarely","(3) Sometimes","(4) Often"]`

### Q14: How often do you feel that no one really knows you well?

- Question ID: `fec27a70-ea96-4c52-e9c3-ae3e624c54c6`
- Type: `checkbox`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `explicit_optional`
- Options: `["(1) Never","(2) Rarely","(3) Sometimes","(4) Often"]`

### Q15: How often do you feel isolated from others?

- Question ID: `7cfab126-2551-4a71-ca78-73ca83f39bf0`
- Type: `checkbox`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `explicit_optional`
- Options: `["(1) Never","(2) Rarely","(3) Sometimes","(4) Often"]`

### Q16: How often do you feel you can find companionship when you want it?

- Question ID: `ee69b9de-32d9-4f8e-8fc0-b63cc686080c`
- Type: `checkbox`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `explicit_optional`
- Options: `["(1) Often","(2) Sometimes","(3) Rarely","(4) Never"]`

### Q17: How often do you feel that there are people who really understand 
you?

- Question ID: `c6cda18f-f7d0-4b55-c0a4-c3a02a3b0304`
- Type: `checkbox`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `explicit_optional`
- Options: `["(1) Often","(2) Sometimes","(3) Rarely","(4) Never"]`

### Q18: How often do you feel shy?

- Question ID: `1e09ca47-d416-43e4-98bf-4c5c8b02c585`
- Type: `checkbox`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `explicit_optional`
- Options: `["(1) Never","(2) Rarely","(3) Sometimes","(4) Often"]`

### Q19: How often do you feel that people are around you but not with you?

- Question ID: `7824999d-16dd-411a-b3d9-05c45fdb4b28`
- Type: `checkbox`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `explicit_optional`
- Options: `["(1) Never","(2) Rarely","(3) Sometimes","(4) Often"]`

### Q20: How often do you feel that there are people you can talk to?

- Question ID: `6de39289-ca88-4b5d-a33c-1d8cdcc135dd`
- Type: `checkbox`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `explicit_optional`
- Options: `["(1) Often","(2) Sometimes","(3) Rarely","(4) Never"]`

### Q21: How often do you feel that there are people you can turn to?

- Question ID: `07fcfa65-f868-4221-86c8-3682ca62322b`
- Type: `checkbox`
- Structural role: `expected_every_displayed_instance`
- Platform requiredness: `explicit_optional`
- Options: `["(1) Often","(2) Sometimes","(3) Rarely","(4) Never"]`
