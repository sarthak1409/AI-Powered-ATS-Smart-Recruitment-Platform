def generate_roadmap(missing_skills):
    # Enhanced mock generator with skill-specific templates
    
    roadmap = {}
    
    # Keyword categorization
    soft_skills = {"communication", "leadership", "management", "problem solving", "teamwork", "time management", "negotiation", "presentation", "critical thinking", "adaptability", "creativity"}
    
    devops_tools = {"git", "docker", "kubernetes", "jenkins", "linux", "ci/cd", "terraform", "ansible"}
    
    cloud_platforms = {"aws", "azure", "gcp", "google cloud", "cloud computing", "cloud"}
    
    databases = {"sql", "mysql", "postgresql", "mongodb", "nosql", "redis", "database", "oracle", "sqlite", "dbms"}
    
    data_skills = {"machine learning", "nlp", "data analysis", "pandas", "numpy", "statistics", "pytorch", "tensorflow", "deep learning", "ai", "artificial intelligence"}
    
    web_frameworks = {"react", "angular", "vue", "django", "flask", "fastapi", "spring", "node", "express", "html", "css", "javascript", "typescript"}
    
    business_analytics = {"excel", "power bi", "tableau", "jira", "agile", "scrum", "project management", "requirements gathering", "business analysis"}

    for skill in missing_skills:
        skill_lower = skill.lower()
        
        # Default Plan (General Technical)
        plan_30 = f"Understand the fundamental concepts and terminology of {skill}."
        plan_60 = f"Apply {skill} in small, practical exercises or scenarios."
        plan_90 = f"Integrate {skill} into complex projects and explore advanced use-cases."
        search_suffix = "tutorial"
        
        # 1. Soft Skills Logic
        if any(s in skill_lower for s in soft_skills) or "skill" in skill_lower:
            plan_30 = f"Read highly-rated books or articles on {skill}. Focus on self-awareness."
            plan_60 = f"Practice {skill} in daily interactions. Active listening and feedback seeking."
            plan_90 = f"Lead workshops or mentor others in {skill}. Handle conflict/complex situations using this skill."
            search_suffix = "development tips"
            
        # 2. Databases (Specific SQL Logic requested)
        elif any(s in skill_lower for s in databases):
             plan_30 = f"Master fundamental queries (SELECT, INSERT, UPDATE, DELETE) and understand Normalization in {skill}."
             plan_60 = f"Practice complex JOINS, Subqueries, and Indexing. Design a schema for a real-world app."
             plan_90 = f"Focus on Query Optimization, Stored Procedures, and scaling {skill} for high-traffic systems."
             search_suffix = "full course database design"

        # 3. Cloud Computing
        elif any(s in skill_lower for s in cloud_platforms):
            plan_30 = f"Learn core services: Compute (EC2/VM), Storage (S3/Blob), and Networking (VPC/VNet) in {skill}."
            plan_60 = f"Deploy a web application with Auto-scaling and Load Balancing using {skill}."
            plan_90 = f"Master 'Infrastructure as Code' and design secure, cost-optimized architectures."
            search_suffix = "certification course"

        # 4. DevOps & Tools (Excluding Cloud)
        elif any(s in skill_lower for s in devops_tools):
            plan_30 = f"Install {skill} and master the CLI commands. Understand the workflow it solves."
            plan_60 = f"Build a CI/CD pipeline or automated workflow incorporating {skill}."
            plan_90 = f"Implement monitoring, logging, and security best practices for {skill}."
            search_suffix = "crash course"

        # 5. Data Science / AI
        elif any(s in skill_lower for s in data_skills):
            plan_30 = f"Learn the mathematical foundations and usage of {skill} for data manipulation."
            plan_60 = f"Build a predictive model or insightful visualization dashboard using {skill}."
            plan_90 = f"Deploy models to production and optimize for large implementations of {skill}."
            search_suffix = "project walkthrough"

        # 6. Web & Programming
        elif any(s in skill_lower for s in web_frameworks):
            plan_30 = f"Build a 'Hello World' app. Understand the directory structure and core syntax of {skill}."
            plan_60 = f"Create a CRUD app connecting {skill} to a backend or database."
            plan_90 = f"Build a complex Full Stack clone (e.g., E-commerce) focusing on security and performance."
            search_suffix = "build app tutorial"

        # 7. Business & Non-Technical IT (New Category)
        elif any(s in skill_lower for s in business_analytics):
            plan_30 = f"Learn the interface and basic functions/methodologies of {skill}."
            plan_60 = f"Create comprehensive reports, dashboards, or project boards using {skill}."
            plan_90 = f"Analyze complex business case studies and optimize workflows using {skill}."
            search_suffix = "advanced training"

        # Generate a dynamic YouTube search link
        yt_link = f"https://www.youtube.com/results?search_query=learn+{skill.replace(' ', '+')}+{search_suffix.replace(' ', '+')}"
        
        roadmap[skill] = {
            "30_days": plan_30,
            "60_days": plan_60,
            "90_days": plan_90,
            "resource_link": yt_link
        }
        
    return roadmap
