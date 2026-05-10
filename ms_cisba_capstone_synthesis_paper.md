# Integrated Data Analytics and Security Monitoring Dashboard
## MS-CISBA Capstone Synthesis Paper

### Introduction
Organizations increasingly depend on large volumes of operational and transactional data to support decision-making, performance evaluation, and security monitoring. However, many organizations still struggle with fragmented systems where business analytics, operational monitoring, and cybersecurity monitoring are separated across multiple platforms. This separation limits visibility into organizational performance and makes it difficult to identify anomalies, monitor system activity, and respond to potential risks in real time.

The purpose of this capstone project was to develop an Integrated Data Analytics and Security Monitoring Dashboard that demonstrates the synthesis of foundational concepts from the Master of Science in Computer Information Systems and Business Analytics (MS-CISBA) program. The prototype integrates business analytics, software development, data management, and cybersecurity monitoring into a single analytical platform capable of visualizing business performance while simultaneously monitoring system activity.

The dashboard was implemented using Python, Streamlit, SQLite, pandas, Plotly, and supporting analytical libraries. The system loads operational datasets and security log data into a centralized database structure, performs analytical processing, identifies suspicious system behavior, and presents the results through interactive dashboards and visualizations. The project demonstrates how analytics and security monitoring can coexist within a unified system to support more informed operational and strategic decision-making.

### Foundational Qualities of the MS-CISBA Curricular Areas

#### Software Systems (SS)
The foundational quality of Software Systems is the ability to design, develop, integrate, and maintain software applications that solve organizational problems efficiently and reliably. Software Systems emphasizes system architecture, application development, modular programming, integration of components, and user interaction.

This capstone project demonstrates Software Systems concepts through the design and implementation of the integrated dashboard application. The system was developed using modular Python architecture with separate components for analytics processing, database management, security monitoring, logging, and visualization. Streamlit was used to create an interactive user interface capable of displaying charts, metrics, alerts, and reports dynamically.

The project also demonstrates the importance of software integration. Multiple modules communicate with each other to support data ingestion, processing, analysis, and visualization. The dashboard interface integrates business analytics outputs with cybersecurity monitoring results into a unified application environment. Authentication and logging mechanisms further demonstrate software system design principles focused on usability, maintainability, and operational monitoring.

#### Business Analytics (BA)
The foundational quality of Business Analytics is the use of data-driven methods to generate insights that support decision-making and organizational performance evaluation. Business Analytics focuses on extracting value from data through descriptive, predictive, and prescriptive analysis.

This project demonstrates Business Analytics through the processing and visualization of operational datasets. The system calculates key performance indicators (KPIs), identifies trends, summarizes regional performance, and analyzes business metrics through interactive charts and dashboards. The analytics engine uses pandas and numerical processing libraries to transform raw data into meaningful summaries and visual insights.

Several dashboard components reflect business analytics functionality, including revenue trend analysis, category performance, customer segmentation, KPI summaries, and trend visualizations. Plotly visualizations provide interactive graphical representations that improve interpretability and support exploratory analysis. The dashboard demonstrates how organizations can transform raw operational data into actionable information for strategic planning and operational improvement.

#### Data Management (DM)
The foundational quality of Data Management is the organization, storage, retrieval, validation, and governance of data to ensure accuracy, accessibility, and efficient usage. Data Management focuses on database structures, data modeling, storage systems, data integrity, and query optimization.

This capstone project demonstrates Data Management through the use of a centralized SQLite database that stores business datasets and security monitoring logs. The system supports dataset ingestion, validation, querying, and structured storage. Database modules automate the loading of CSV datasets into relational structures while supporting efficient retrieval for analytics and monitoring operations.

The dashboard includes a dedicated data management section that enables users to upload datasets, review database statistics, and inspect records. Structured data storage supports efficient analytics processing and ensures that business and security information can be queried consistently across modules. The project demonstrates how effective data management serves as the foundation for analytics and operational monitoring systems.

#### Cybersecurity and Networking (CN)
The foundational quality of Cybersecurity and Networking is the protection of systems, networks, and data through monitoring, threat detection, secure communication, and risk management practices. Cybersecurity and Networking focuses on identifying vulnerabilities, monitoring suspicious behavior, protecting sensitive information, and maintaining system integrity.

This project demonstrates Cybersecurity and Networking concepts through the implementation of a security monitoring module integrated into the analytics dashboard. The system analyzes login activity, failed authentication attempts, suspicious IP addresses, abnormal login times, and event patterns to identify potentially risky behavior.

Security monitoring features include login activity heatmaps, suspicious event tracking, failed login summaries, and risk alerts. The project also incorporates logging functionality that records system operations and application events. These monitoring capabilities demonstrate how cybersecurity concepts can be integrated directly into operational analytics environments to improve organizational awareness and threat visibility.

### Process Understanding and Connection Between Curricular Areas
The capstone project demonstrates a process-oriented synthesis of Software Systems, Business Analytics, Data Management, and Cybersecurity and Networking. Rather than functioning independently, each curricular area contributes to an integrated workflow that supports organizational analytics and monitoring.

The process begins with data ingestion, where operational datasets and security logs are loaded into the centralized database environment. Data Management principles ensure that the datasets are validated, structured, and stored efficiently for later retrieval. Once the data is available, the Business Analytics module processes the information to calculate KPIs, identify trends, and generate performance summaries.

Simultaneously, the Cybersecurity and Networking module evaluates system logs and authentication activity to detect abnormal patterns and suspicious behavior. The system identifies failed login spikes, unusual activity patterns, and potentially risky events that may indicate security threats or unauthorized access attempts.

Software Systems concepts provide the architectural framework that integrates these components into a functional application. The dashboard interface acts as the presentation layer where users can interact with analytics, security monitoring outputs, and database information in real time. Without the software integration layer, the analytics, data management, and monitoring modules would remain disconnected systems.

The integrated workflow can therefore be summarized as:

Operational and security data → Database storage and validation → Analytics and monitoring engines → Visualization and alerts → Organizational decision support.

This process demonstrates that organizational intelligence is most effective when analytics, security monitoring, and data management are integrated into a unified software system. The capstone prototype reflects this synthesis by combining multiple curricular areas into a practical and functional artifact.

### Portfolio Evolution and Project Development
The development of this capstone project reflects the evolution of knowledge and technical skills developed throughout the MS-CISBA program. Several earlier projects and portfolio artifacts contributed directly to the final synthesis prototype.

Software Systems coursework contributed foundational programming and application development skills used to build the modular dashboard architecture. Previous Python projects and software engineering exercises supported the implementation of reusable modules, dashboard navigation, and application integration.

Business Analytics coursework contributed analytical techniques used throughout the dashboard, including KPI development, trend analysis, data visualization, and business performance evaluation. Prior analytics assignments involving dashboards and visualization tools helped shape the design of the analytical reporting components.

Data Management coursework contributed database concepts related to relational storage, structured datasets, querying, and data organization. Earlier SQL and database exercises informed the design of the SQLite database structure and data ingestion process.

Cybersecurity and Networking coursework contributed concepts related to system monitoring, event logging, suspicious activity detection, and security awareness. The implementation of failed login monitoring, suspicious IP tracking, and risk alerts reflects cybersecurity principles explored throughout the curriculum.

The capstone project therefore represents the culmination of multiple evolutions across the MS-CISBA portfolio. Rather than focusing on a single discipline, the project synthesizes competencies from all curricular areas into a unified enterprise-oriented analytical platform.

### Conclusion
The Integrated Data Analytics and Security Monitoring Dashboard demonstrates a feasible synthesis of foundational concepts from the MS-CISBA program. The project integrates Software Systems, Business Analytics, Data Management, and Cybersecurity and Networking into a single prototype capable of supporting operational insights and security monitoring within a unified environment.

The dashboard demonstrates how modern organizations can benefit from centralized analytical systems that combine business intelligence with cybersecurity awareness. By integrating operational analytics, database management, and security monitoring into one application, the project reflects the interdisciplinary nature of enterprise information systems.

The prototype also demonstrates strong potential for future expansion. A fully realized version of the system could incorporate cloud deployment, real-time streaming data, machine learning-based anomaly detection, role-based access control, and enterprise-scale database architectures. Additional enhancements could improve scalability, automation, and predictive monitoring capabilities.

Overall, the capstone project successfully demonstrates the synthesis of multiple MS-CISBA curricular areas through a practical, functional, and scalable analytical system. The project reflects both the technical and conceptual integration required to address modern organizational challenges involving data analytics, operational visibility, and cybersecurity monitoring.

