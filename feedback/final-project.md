# Final Capstone Feedback

**DRAFT AS OF 2026-05-12**

This is provisional dry-run feedback based on the repository contents visible before the final submission window fully closes. I reviewed the repository as submitted capstone evidence, including the portfolio materials, prototype source, synthesis paper, slide deck, and recorded presentation.

## Provisional Rubric Posture

**Provisional Rubric Score:** `75/100`

This score is not final until the post-deadline review and debrief are complete. The work has the main capstone components present, but the current submission is materially limited by repository organization, a broken dependency file, and unresolved documentation polish issues.

## Required Component Flags

No major final component is missing in this dry run. I found a prototype, data files, synthesis paper, slides, video presentation, proposal material, and curricular-area reflection evidence.

However, several components are difficult to evaluate cleanly because the repository does not follow the requested final-project structure. The required portfolio area folders, final synthesis prototype folder, and additional-deliverables folder are not clearly separated in the requested way. This does not make the artifacts disappear, but it does reduce navigability and will have evaluation consequence under portfolio structure, documentation, and professionalism/readiness.

## What Is Strong

The project idea is coherent: an integrated Streamlit dashboard that combines business analytics, data management, software implementation, and security monitoring in one environment. The synthesis paper explains the four curricular areas clearly and gives a process model that connects operational/security data, storage, analytics/monitoring logic, visualization, and decision support.

The recorded presentation is present and within the required time range. It addresses the produced artifact, explains the dashboard, discusses the technology stack, and forecasts future improvements such as cloud deployment, streaming analytics, machine-learning anomaly detection, role-based access control, and enterprise database architecture.

The curricular reflections are substantive. They give a broad account of your growth across analytics, data management, software systems, and cybersecurity/networking, including strengths and continuing learning gaps.

## What Needs Attention

The root `README.md` begins with an unresolved merge-conflict marker. That is a significant professionalism issue because the README is the first navigation point for the final portfolio.

The submitted `requirements.txt` does not install cleanly in the review environment. It pins `numpy==2.3.2` while also pinning `matplotlib==3.8.1`, which requires `numpy<2`. That makes the documented setup path fail before the dashboard can be reproduced from the repository instructions.

The prototype source compiles, and the Streamlit app did return HTTP 200 in an already-equipped local environment. That is good evidence that the UI can serve. But because the dependency file fails, the project is not fully reproducible from the documented setup path.

The prototype contains duplicated or merged module content in places such as `analytics.py` and `security_monitor.py`. This does not prevent compilation, but it makes the code harder to trust, maintain, and explain as a final artifact.

Some implemented features are still placeholders. For example, the data-management upload page displays a CSV preview but says saving to the database is not implemented. That limits the strength of the data-management claim in the produced artifact.

## Structure and Navigation Feedback

The repository needs a clearer final-submission structure. The requested final portfolio should make these areas easy to identify from the root:

- Software Systems
- Business Analytics
- Data Management
- Cybersecurity and Networking
- Synthesis Prototype Project Demo
- Additional deliverables, including report, slides, and video

Your artifacts are present, but they are scattered across top-level files, assignment folders, duplicate project folders, and differently named proposal folders. The final reader should not need to infer which version is final.

## Synthesis Feedback

The synthesis argument is strongest in the paper and video. The paper clearly defines SS, BA, DM, and CN and explains how the areas operate together.

The prototype shows the same synthesis, but with uneven implementation depth. Software Systems and Business Analytics are the clearest. Data Management is present through SQLite/database modules and sample CSVs, but the dashboard's upload-to-database path is still placeholder-level. Cybersecurity/Networking is represented through monitoring logic and security-log analysis, but it is mostly simulated monitoring rather than hardened system security.

## Prototype Feedback

The prototype has real implementation substance: Streamlit UI, analytics helpers, security-monitoring functions, SQLite database manager code, sample business data, sample security logs, and scripts for generating datasets.

The most important correction is reproducibility. A reader should be able to clone the repo, install dependencies, and run the documented command without resolving version conflicts manually. Fixing `requirements.txt`, removing merge-conflict residue, and clarifying the single final project folder would substantially improve the artifact.

## Paper / Report Feedback

The paper is concise, readable, and aligned with the assignment parameters. It defines the curricular areas in your own terms, gives a process understanding of how the areas connect, and refers to portfolio evolution at a broad level.

The main improvement would be more specific references to exact portfolio artifacts and exact prototype files. The synthesis claim is sound, but it would be stronger if it pointed to concrete evidence rather than mostly describing categories of coursework.

## Presentation Feedback

The video presentation is a meaningful part of the submission. It explains the project purpose, problem, objective, technology stack, dashboard functions, curricular synthesis, and future-state improvements.

The slide deck itself is much thinner than the spoken presentation. Many slides contain only titles, and several later slides are image snapshots. The video compensates for some of that, but the deck should stand better on its own as a professional presentation artifact.

## Debrief Territory: Feedback Themes

These are broad themes for the debrief conversation, not the specific questions.

1. Project purpose and stakeholder value
2. Curricular synthesis across SS, BA, DM, and CN
3. Prototype architecture and module boundaries
4. Reproducibility and dependency management
5. Data-management implementation depth
6. Security-monitoring assumptions and limits
7. Evidence used in the synthesis paper
8. Repository organization and final-submission professionalism
9. Fully realized future-state design
10. Ownership of implementation choices and next learning steps

## Most Important Next Step

Make the final repository clean and reproducible: resolve the README merge conflict, fix the dependency pins, identify one final prototype folder, and make the root README point directly to each required final deliverable.
