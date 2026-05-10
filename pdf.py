from playwright.sync_api import sync_playwright

def create_pdf_with_links():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        
        html_content = """
        <!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Sarthak Khokhar - Senior Product Analyst</title>
    <link href="https://fonts.googleapis.com/css2?family=Source+Sans+Pro:wght@300;400;600;700&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css">
    <style>
        @page {
            margin-top: 7mm;
            margin-right: 0mm;
            margin-bottom: 0mm;
            margin-left: 0mm;
        }

        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: 'Source Sans Pro', Arial, sans-serif !important;
            font-size: 11pt !important;
            line-height: 1.5;
            color: #333;
            background: #fff;
            max-width: 210mm;
            margin: 0 auto;
            padding: 0;
            -webkit-print-color-adjust: exact !important;
            print-color-adjust: exact !important;
        }

        /* ADD PAGE BREAK AFTER SKILLS SECTION */
        .skills-section {
            page-break-after: always !important;
            break-after: page !important;
        }

        .container {
            background: #fff;
            padding: 0;
        }

        /* Header */
        .header {
            background: #2c3e50 !important;
            color: white !important;
            padding: 30px;
            text-align: center;
            -webkit-print-color-adjust: exact !important;
            print-color-adjust: exact !important;
            color-adjust: exact !important;
        }

        .name {
            font-size: 32px !important;
            font-weight: 700;
            margin-bottom: 8px;
            letter-spacing: 1px;
            color: white !important;
            -webkit-print-color-adjust: exact !important;
            print-color-adjust: exact !important;
        }

        .title {
            font-size: 16px !important;
            font-weight: 700 !important; /* CHANGED FROM 300 TO 700 FOR BOLD */
            margin-bottom: 20px;
            color: #ecf0f1 !important;
            -webkit-print-color-adjust: exact !important;
            print-color-adjust: exact !important;
        }

        .contact-info {
            display: flex;
            justify-content: center;
            gap: 30px;
            flex-wrap: wrap;
            font-size: 12px !important;
            -webkit-print-color-adjust: exact !important;
            print-color-adjust: exact !important;
        }

        .contact-item {
            display: flex;
            align-items: center;
            gap: 8px;
            color: white !important;
            -webkit-print-color-adjust: exact !important;
            print-color-adjust: exact !important;
        }

        .contact-item span {
            color: white !important;
            -webkit-print-color-adjust: exact !important;
            print-color-adjust: exact !important;
        }

        /* Main Content */
        .main-content {
            display: grid;
            grid-template-columns: 65fr 35fr;
            gap: 0;
        }

        .left-column {
            padding: 30px;
            background: #fff;
            border-right: 2px solid #e9ecef;
        }

        .right-column {
            padding: 30px;
            background: #f8f9fa !important;
            -webkit-print-color-adjust: exact !important;
            print-color-adjust: exact !important;
        }

        .section {
            margin-bottom: 30px;
        }

        .section:last-child {
            margin-bottom: 0;
        }

        .section-title {
            font-size: 18px !important;
            font-weight: 700;
            color: #2c3e50 !important;
            margin-bottom: 15px;
            padding-bottom: 8px;
            border-bottom: 2px solid #3498db !important;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            -webkit-print-color-adjust: exact !important;
            print-color-adjust: exact !important;
        }

        /* Summary */
        .summary-text {
            text-align: justify;
            margin-bottom: 15px;
            line-height: 1.6;
            font-size: 10pt !important;
        }

        /* Profiles Section */
        .profile-item {
            display: flex;
            align-items: center;
            gap: 12px;
            margin-bottom: 12px;
            padding: 12px;
            background: white !important;
            border-radius: 8px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.08);
            text-decoration: none;
            color: inherit;
            transition: transform 0.2s ease, box-shadow 0.2s ease;
            -webkit-print-color-adjust: exact !important;
            print-color-adjust: exact !important;
        }

        .profile-item:hover {
            transform: translateY(-2px);
            box-shadow: 0 4px 15px rgba(0,0,0,0.15);
        }

        .profile-icon {
            width: 35px;
            height: 35px;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            color: white !important;
            font-size: 16px !important;
            font-weight: bold;
            -webkit-print-color-adjust: exact !important;
            print-color-adjust: exact !important;
        }

        .profile-icon.linkedin {
            background: #0077b5 !important;
        }

        .profile-icon.github {
            background: #333 !important;
        }

        .profile-icon.kaggle {
            background: #20beff !important;
        }

        /* Fallback text for icons */
        .profile-icon.linkedin::after {
            content: "in";
            font-family: Arial, sans-serif;
            font-weight: bold;
            font-size: 14px;
        }

        .profile-icon.github::after {
            content: "git";
            font-family: Arial, sans-serif;
            font-weight: bold;
            font-size: 12px;
        }

        .profile-icon.kaggle::after {
            content: "K";
            font-family: Arial, sans-serif;
            font-weight: bold;
            font-size: 16px;
        }

        @media print {
            .profile-icon i {
                display: none;
            }
        }

        .profile-details {
            flex: 1;
        }

        .profile-name {
            font-weight: 600;
            color: #2c3e50;
            margin-bottom: 2px;
            font-size: 11px !important;
        }

        .profile-url {
            font-size: 9px !important;
            color: #666;
        }

        /* Skills */
        .skill-item {
            margin-bottom: 15px;
            padding: 12px;
            background: white !important;
            border-radius: 6px;
            border-left: 4px solid #3498db !important;
            -webkit-print-color-adjust: exact !important;
            print-color-adjust: exact !important;
        }

        .skill-category {
            font-weight: 600;
            color: #2c3e50 !important;
            margin-bottom: 5px;
            -webkit-print-color-adjust: exact !important;
            print-color-adjust: exact !important;
        }

        .skill-list {
            color: #555;
            font-size: 10px !important;
            line-height: 1.4;
        }

        /* Experience */
        .job {
            margin-bottom: 25px;
            page-break-inside: avoid;
        }

        .job-header {
            margin-bottom: 12px;
        }

        .company {
            font-size: 16px !important;
            font-weight: 700;
            color: #3498db !important;
            margin-bottom: 3px;
            -webkit-print-color-adjust: exact !important;
            print-color-adjust: exact !important;
        }

        .position {
            font-size: 14px !important;
            font-weight: 600;
            color: #2c3e50;
            margin-bottom: 5px;
        }

        .job-meta {
            font-size: 10px !important;
            color: #666;
            margin-bottom: 10px;
        }

        .client-info {
            background: #e8f4f8 !important;
            padding: 10px;
            border-radius: 4px;
            margin: 8px 0;
            border-left: 3px solid #3498db !important;
            font-size: 11px !important;
            -webkit-print-color-adjust: exact !important;
            print-color-adjust: exact !important;
        }

        .client-title {
            font-weight: 600;
            margin-bottom: 3px;
        }

        .subsection-title {
            font-weight: 600;
            color: #2c3e50 !important;
            margin: 12px 0 8px 0;
            font-size: 12px !important;
            -webkit-print-color-adjust: exact !important;
            print-color-adjust: exact !important;
        }

        ul {
            margin-left: 18px;
            margin-bottom: 8px;
        }

        li {
            margin-bottom: 6px;
            font-size: 10px !important;
            line-height: 1.4;
        }

        .job li,
        .project li {
            font-size: 11px !important;
            line-height: 1.5;
        }

        .highlight {
            color: #3498db !important;
            font-weight: 600;
            -webkit-print-color-adjust: exact !important;
            print-color-adjust: exact !important;
        }

        /* Projects */
        .project {
            margin-bottom: 20px;
            page-break-inside: avoid;
        }

        .project-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 8px;
        }

        .project-name {
            font-weight: 700;
            color: #2c3e50;
            font-size: 13px !important;
        }

        /* PROJECT LINK WITH ICON - Similar to Profile Links */
        .project-link {
            display: inline-flex;
            align-items: center;
            gap: 6px;
            color: #3498db !important;
            text-decoration: none !important;
            font-size: 11px !important;
            font-weight: 600;
            padding: 4px 8px;
            border-radius: 4px;
            background: rgba(52, 152, 219, 0.1) !important;
            border: 1px solid rgba(52, 152, 219, 0.2) !important;
            transition: all 0.2s ease;
            -webkit-print-color-adjust: exact !important;
            print-color-adjust: exact !important;
        }

        .project-link:hover {
            background: rgba(52, 152, 219, 0.15) !important;
            border-color: rgba(52, 152, 219, 0.4) !important;
            transform: translateY(-1px);
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }

        /* Project Link Icon */
        .project-link-icon {
            width: 16px;
            height: 16px;
            border-radius: 3px;
            display: flex;
            align-items: center;
            justify-content: center;
            background: #3498db !important;
            color: white !important;
            font-size: 10px !important;
            -webkit-print-color-adjust: exact !important;
            print-color-adjust: exact !important;
        }

        /* Icon fallbacks for print */
        .project-link-icon::after {
            content: "🌐";
            font-size: 10px;
            display: none;
        }

        @media print {
            .project-link-icon i {
                display: none !important;
            }
            
            .project-link-icon::after {
                display: block !important;
            }
        }

        /* Education */
        .education-item {
            margin-bottom: 15px;
            padding: 12px;
            background: #ffffff !important;
            border-radius: 6px;
            border-left: 4px solid #27ae60 !important;
            -webkit-print-color-adjust: exact !important;
            print-color-adjust: exact !important;
        }

        .education-header {
            display: flex;
            justify-content: space-between;
            margin-bottom: 5px;
        }

        .institution {
            font-weight: 600;
            color: #27ae60 !important;
            font-size: 11px !important;
            -webkit-print-color-adjust: exact !important;
            print-color-adjust: exact !important;
        }

        .year {
            font-size: 10px !important;
            color: #666;
        }

        .degree-info {
            display: flex;
            justify-content: space-between;
            font-size: 10px !important;
            color: #555;
        }

        .cert-name {
            font-size: 10px !important;
            color: #333;
        }

        .cert-provider {
            font-size: 9px !important;
            color: #f39c12 !important;
            font-weight: 600;
            -webkit-print-color-adjust: exact !important;
            print-color-adjust: exact !important;
        }

        /* Print-specific styles */
        @media print {
            * {
                -webkit-print-color-adjust: exact !important;
                print-color-adjust: exact !important;
                color-adjust: exact !important;
            }

            body {
                font-family: 'Source Sans Pro', Arial, sans-serif !important;
                -webkit-print-color-adjust: exact !important;
                print-color-adjust: exact !important;
            }

            /* Force page break after skills */
            .skills-section {
                page-break-after: always !important;
                break-after: page !important;
            }

            /* Force exact font sizes in print */
            .name { font-size: 28px !important; }
            .title { 
                font-size: 14px !important; 
                font-weight: 700 !important; /* ALSO UPDATED FOR PRINT */
            }
            .contact-info { font-size: 11px !important; }
            .section-title { font-size: 16px !important; }
            .summary-text { font-size: 9pt !important; }
            .job li, .project li { font-size: 10pt !important; }
            
            .profile-icon i {
                display: none !important;
            }
            
            .profile-icon::after {
                display: block !important;
            }

            /* Print styles for project links */
            .project-link {
                background: rgba(52, 152, 219, 0.1) !important;
                border: 1px solid rgba(52, 152, 219, 0.3) !important;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <!-- Header -->
        <div class="header">
            <h1 class="name">SARTHAK KHOKHAR</h1>
            <p class="title">Senior Product Analyst</p>
            <div class="contact-info">
                <div class="contact-item">
                    <span>📧</span>
                    <span>khokhar.sarthak.k1412@gmail.com</span>
                </div>
                <div class="contact-item">
                    <span>📱</span>
                    <span>+91-8849256374</span>
                </div>
                <div class="contact-item">
                    <span>📍</span>
                    <span>Bangalore, India</span>
                </div>
                <div class="contact-item">
                    <span>🔗</span>
                    <span>linkedin.com/in/sarthak-khokhar</span>
                </div>
            </div>
        </div>

        <!-- Main Content -->
        <div class="main-content">
            <!-- Left Column (65%) -->
            <div class="left-column">
                <!-- Summary -->
                <div class="section">
                    <h2 class="section-title">Summary</h2>
                    <p class="summary-text">
                        Experienced Product Analyst at Start.io, a leading Ad-Tech company. Specializing in data analytics, modelling, and visualization with 4 years of experience. Proficient in statistical analysis, A/B testing, ETL processes, and developing dashboards using SQL, Python (Pandas), Excel, and Tableau. Known for strong problem-solving skills and meeting deadlines in high-pressure environments.
                    </p>
                </div>

                <!-- Experience -->
                <div class="section">
                    <h2 class="section-title">Experience</h2>
                    
                    <div class="job">
                        <div class="job-header">
                            <div class="company">START.IO</div>
                            <div class="position">Senior Product Analyst</div>
                            <div class="job-meta">Tel Aviv, Israel • Remote | Oct 2023 – Till now</div>
                        </div>
                        
                        <div class="subsection-title">Responsibilities:</div>
                        <ul>
                            <li>Collaborated with <span class="highlight">Data Science, Product managers, and Engineering teams</span> to implement algorithms and develop features via <span class="highlight">A/B testing</span>, improving the RTB protocol and driving product innovation.</li>
                            <li>Designed <span class="highlight">Tableau</span> dashboards and alerts integrated with <span class="highlight">Jenkins and data pipelines (ETL)</span> to monitor key business metrics, troubleshoot issues, and ensure data accuracy.</li>
                            <li>Took initiative to recommend and design analytical tools, like <span class="highlight">A/B test automation</span>, to aid product managers in making data-driven decisions and improving operations.</li>
                        </ul>

                        <div class="subsection-title">Key Achievements:</div>
                        <ul>
                            <li>Led an A/B test for multi-size ad support feature, driving a <span class="highlight">15% uplift in revenue and 17% profit increase</span>; delivered actionable advertiser-level insights by excluding underperformers, ensuring scalable rollout.</li>
                            <li>Identified loss-making apps through performance analysis and implemented blocking strategies, resulting in <span class="highlight">5%-7% cost savings</span> and improved overall campaign profitability.</li>
                            <li>Initiated the update of the quarterly revenue method, enhancing finance team planning with a fbProphet model achieving <span class="highlight">72% R2 and 4.8% MAPE</span>.</li>
                            <li>Proposed a product to empower publishers, leveraging consulting industry experience, fostering a win-win situation for publishers and start.io.</li>
                        </ul>
                    </div>

                    <div class="job">
                        <div class="job-header">
                            <div class="company">KANTAR</div>
                            <div class="position">Senior Business Analyst • Team Lead</div>
                            <div class="job-meta">Bangalore, India | Oct 2021 – Oct 2023</div>
                        </div>

                        <div class="client-info">
                            <div class="client-title">Client: Car Manufacturer, USA</div>
                            <div>Technologies: Python (Pandas, Numpy), Excel, Power BI, R-Studio, Machine learning</div>
                        </div>
                        
                        <div class="subsection-title">Responsibilities:</div>
                        <ul>
                            <li>Proficient in <span class="highlight">ETL</span> using <span class="highlight">SQL, Alteryx, Python, and Pandas</span> with effective time management, task prioritization, and meeting deadlines.</li>
                            <li>Skilled in conducting <span class="highlight">Time Series Analysis</span> using Machine Learning techniques such as Linear Regression and Logistic Regression, and significance testing to evaluate the impact of marketing and promotional activities on sales.</li>
                            <li>Develop automated dashboards in <span class="highlight">MS Excel and Power BI</span>, enhancing operational efficiency and time management.</li>
                            <li>Proficient in A/B testing to assess media impact on sales, facilitating data-driven decision-making.</li>
                            <li>Experienced in managing end-to-end analytics projects, optimizing media strategies, and maximizing sales through data-driven insights, statistical analysis, experimentation, test design, and structured solution development.</li>
                        </ul>

                        <div class="subsection-title">Key Achievements:</div>
                        <ul>
                            <li>Contributed to a <span class="highlight">43.73% increase in sales and revenue</span> and a <span class="highlight">49.57% growth in EBITDA</span> in Q3 2021 by developing and presenting visualization dashboards to clients.</li>
                            <li>Created a time-saving product, reducing operational time by <span class="highlight">75%</span> and improving team efficiency and accuracy.</li>
                            <li>Led a team to optimize processes using new-age technologies such as Python, SQL, Excel VBA, and R Studio, resulting in a reduction of team size from <span class="highlight">8 to 6 members</span> and increased efficiency.</li>
                            <li>Expertise in SQL, data visualization, project management, large datasets, Python analysis, and advanced Excel. Effective communication and collaboration.</li>
                        </ul>
                    </div>
                </div>

                <!-- Education -->
                <div class="section">
                    <h2 class="section-title">Education</h2>
                    
                    <div class="education-item">
                        <div class="education-header">
                            <div class="institution">Institute of Infrastructure, Technology, Research, and Management</div>
                            <div class="year">2021</div>
                        </div>
                        <div class="degree-info">
                            <span>Bachelor Of Engineering</span>
                            <span>CGPA: 8.91</span>
                        </div>
                    </div>
                    
                    <div class="education-item">
                        <div class="education-header">
                            <div class="institution">Gujarat Board</div>
                            <div class="year">2017</div>
                        </div>
                        <div class="degree-info">
                            <span>HSC</span>
                            <span>PR: 92.39</span>
                        </div>
                    </div>

                    <div class="education-item">
                        <div class="education-header">
                            <div class="institution">Gujarat Board</div>
                            <div class="year">2015</div>
                        </div>
                        <div class="degree-info">
                            <span>SSC</span>
                            <span>PR: 96.36</span>
                        </div>
                    </div>
                </div>
            </div>

            <!-- Right Column (35%) -->
            <div class="right-column">
                <!-- Profiles -->
                <div class="section">
                    <h2 class="section-title">Profiles</h2>
                    
                    <a href="https://www.linkedin.com/in/sarthak-khokhar/" class="profile-item" target="_blank">
                        <div class="profile-icon linkedin">
                            <i class="fab fa-linkedin-in"></i>
                        </div>
                        <div class="profile-details">
                            <div class="profile-name">LinkedIn</div>
                            <div class="profile-url">linkedin.com/in/sarthak-khokhar</div>
                        </div>
                    </a>

                    <a href="https://github.com/SarthakK337" class="profile-item" target="_blank">
                        <div class="profile-icon github">
                            <i class="fab fa-github"></i>
                        </div>
                        <div class="profile-details">
                            <div class="profile-name">GitHub</div>
                            <div class="profile-url">github.com/SarthakK337</div>
                        </div>
                    </a>

                    <a href="https://www.kaggle.com/sarthakkhokhar" class="profile-item" target="_blank">
                        <div class="profile-icon kaggle">
                            <i class="fab fa-kaggle"></i>
                        </div>
                        <div class="profile-details">
                            <div class="profile-name">Kaggle</div>
                            <div class="profile-url">kaggle.com/sarthakkhokhar</div>
                        </div>
                    </a>
                </div>

                <!-- Skills - NOW WITH PAGE BREAK CLASS -->
                <div class="section skills-section">
                    <h2 class="section-title">Skills</h2>
                    
                    <div class="skill-item">
                        <div class="skill-category">Languages</div>
                        <div class="skill-list">SQL, Python (Pandas, Numpy), Excel (pivot tables, VLook-up, graphs), DAX, Excel VBA, R Studio, GenAI, Agentic-AI</div>
                    </div>
                    
                    <div class="skill-item">
                        <div class="skill-category">Visualization</div>
                        <div class="skill-list">MS Excel, Tableau, Python(Matplotlib, Dash), Power BI</div>
                    </div>
                    
                    <div class="skill-item">
                        <div class="skill-category">Tools</div>
                        <div class="skill-list">Vertica, DBeaver, Jupyter Notebook, Gitlab, Github, Jenkins, Pycharm</div>
                    </div>
                    
                    <div class="skill-item">
                        <div class="skill-category">ML Models</div>
                        <div class="skill-list">Linear Regression, ARIMA, SARIMA, Prophet, XGBoost</div>
                    </div>
                </div>

                <!-- Projects - WILL NOW START ON NEW PAGE -->
                <div class="section">
                    <h2 class="section-title">Projects</h2>
                    
                    <div class="project">
                        <div class="project-header">
                            <div class="project-name">Data Analyst - AI Agent</div>
                            <a href="https://deepsight.streamlit.app/" class="project-link" target="_blank">
                                <div class="project-link-icon">
                                    <i class="fas fa-external-link-alt"></i>
                                </div>
                                Live Demo
                            </a>
                        </div>
                        <ul>
                            <li>Created a <span class="highlight">self-service conversational analytics platform</span> that enabled non-technical users to analyze datasets via natural language, reducing reliance on manual SQL/Python queries.</li>
                            <li>Accelerated data-driven decision making by integrating LLM-powered agents for query clarification, automated code generation, and interactive dashboard creation.</li>
                            <li>Improved analysis efficiency and accuracy through automated data validation, session state management, and reproducible logging of all interactions.</li>
                            <li>Delivered a scalable framework that democratizes data insights, empowering stakeholders to quickly explore patterns and generate actionable insights from raw CSV data.</li>
                        </ul>
                    </div>

                    <div class="project">
                        <div class="project-header">
                            <div class="project-name">Dashboard Builder - AI Agent</div>
                            <a href="https://dashbuilder.streamlit.app/" class="project-link" target="_blank">
                                <div class="project-link-icon">
                                    <i class="fas fa-external-link-alt"></i>
                                </div>
                                Try App
                            </a>
                        </div>
                        <ul>
                            <li>Built a Streamlit multimodal analytics app (Dashboard / Assistant / Analyst) that converts CSVs into interactive dashboards, runnable analyses, or natural-language answers</li>
                            <li>Integrated Gemini LLM to auto-generate mode-specific Python/Plotly code and data insights with session-state context.</li>
                            <li>Implemented data validation, type detection, sandboxed code execution, and automated error diagnostics for reliable analysis.</li>
                            <li>Enabled non-technical users with conversational clarifications, versioned dashboard save/load, and reproducible logging.</li>
                        </ul>
                    </div>
                </div>
            </div>
        </div>
    </div>
</body>
</html>
        """
        
        page.set_content(html_content, wait_until='networkidle')
        page.wait_for_timeout(2000)
        
        # PDF generation with proper margins
        page.pdf(
            path='resume_with_bold_title.pdf',
            format='A4',
            margin={
                'top': '15mm',
                'right': '10mm',
                'bottom': '15mm',
                'left': '10mm'
            },
            print_background=True,
            prefer_css_page_size=True,
            display_header_footer=False,
            scale=1.0
        )
        browser.close()
        print("PDF generated with bold Senior Product Analyst title!")

create_pdf_with_links()

