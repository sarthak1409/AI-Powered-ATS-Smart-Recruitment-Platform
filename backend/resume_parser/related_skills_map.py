# Advanced AI Feature: Domain-Aware Related Skills Mapping
# The AI reads the resume, detects the user's domain(s), and ONLY suggests
# skills/libraries/tools that are relevant to their specific domain.

# ============================================================
# DOMAIN DETECTION: Keywords that indicate a specific domain
# ============================================================

DOMAIN_INDICATORS = {
    "data_science": {
        "skills": ["python", "pandas", "numpy", "matplotlib", "seaborn", "scikit-learn", 
                   "sklearn", "data analysis", "data visualization", "statistics", "r",
                   "jupyter", "tableau", "power bi", "big data", "hadoop", "spark",
                   "data science", "eda", "data cleaning", "data wrangling", "excel",
                   "data engineering", "etl", "databricks"],
        "text_keywords": ["data scientist", "data analyst", "data science", "data analysis", 
                          "statistical", "analytics", "visualization", "exploratory",
                          "dataset", "data mining", "business intelligence", "bi developer",
                          "data engineer", "etl", "data pipeline", "data warehouse"]
    },
    "machine_learning": {
        "skills": ["machine learning", "deep learning", "tensorflow", "keras", "pytorch",
                   "scikit-learn", "sklearn", "nlp", "computer vision", "opencv",
                   "neural networks", "transformers", "huggingface", "nltk", "spacy",
                   "xgboost", "lightgbm", "model", "ai", "artificial intelligence"],
        "text_keywords": ["machine learning", "deep learning", "neural network", "model training",
                          "prediction", "classification", "regression", "clustering",
                          "natural language processing", "computer vision", "image recognition",
                          "text mining", "sentiment analysis", "chatbot", "recommendation system",
                          "feature engineering", "hyperparameter", "training", "inference",
                          "artificial intelligence", "ai engineer", "ml engineer", "mlops"]
    },
    "web_frontend": {
        "skills": ["html", "css", "javascript", "typescript", "react", "angular", "vue",
                   "next.js", "nuxt.js", "redux", "jquery", "bootstrap", "tailwind",
                   "sass", "webpack", "vite", "babel", "graphql", "responsive design"],
        "text_keywords": ["frontend", "front-end", "front end", "ui developer", "web designer",
                          "user interface", "responsive", "single page application", "spa",
                          "component", "landing page", "web application", "website",
                          "browser", "dom", "css animation", "web development"]
    },
    "web_backend": {
        "skills": ["node.js", "express", "django", "flask", "fastapi", "spring", "spring boot",
                   "laravel", "ruby on rails", "asp.net", "rest api", "graphql",
                   "microservices", "authentication", "jwt", "oauth"],
        "text_keywords": ["backend", "back-end", "back end", "server side", "api development",
                          "web services", "middleware", "server", "endpoint", "routing",
                          "crud", "authentication", "authorization", "session management"]
    },
    "mobile_development": {
        "skills": ["android", "ios", "flutter", "react native", "swift", "kotlin", "dart",
                   "xamarin", "ionic", "jetpack compose", "swiftui"],
        "text_keywords": ["mobile app", "mobile developer", "android developer", "ios developer",
                          "mobile application", "app development", "play store", "app store",
                          "cross platform", "native app", "hybrid app", "mobile ui"]
    },
    "devops_cloud": {
        "skills": ["docker", "kubernetes", "aws", "azure", "google cloud", "gcp", "jenkins",
                   "terraform", "ansible", "ci/cd", "linux", "nginx", "gitlab ci",
                   "github actions", "helm", "prometheus", "grafana"],
        "text_keywords": ["devops", "cloud engineer", "infrastructure", "deployment", "pipeline",
                          "continuous integration", "continuous deployment", "containerization",
                          "orchestration", "monitoring", "cloud architecture", "sre",
                          "site reliability", "automation", "provisioning", "scaling"]
    },
    "database": {
        "skills": ["mysql", "postgresql", "mongodb", "sqlite", "oracle", "sql server",
                   "redis", "cassandra", "elasticsearch", "dynamodb", "firebase", "sql", "nosql"],
        "text_keywords": ["database", "dba", "database administrator", "query optimization",
                          "schema design", "data modeling", "stored procedure", "replication",
                          "backup", "migration"]
    },
    "cybersecurity": {
        "skills": ["penetration testing", "ethical hacking", "firewall", "encryption",
                   "vulnerability assessment", "siem", "ids", "ips", "owasp"],
        "text_keywords": ["cybersecurity", "security analyst", "penetration testing", 
                          "ethical hacking", "vulnerability", "threat", "malware",
                          "incident response", "security audit", "compliance", "soc"]
    },
    "embedded_iot": {
        "skills": ["c", "c++", "embedded systems", "arduino", "raspberry pi", "iot",
                   "rtos", "microcontroller", "fpga", "vhdl", "matlab"],
        "text_keywords": ["embedded", "iot", "internet of things", "firmware", "microcontroller",
                          "sensor", "actuator", "real-time", "hardware", "pcb", "signal processing"]
    }
}


# ============================================================
# DOMAIN-SPECIFIC RELATED SKILLS
# Only these skills are suggested when a domain is detected
# ============================================================

DOMAIN_RELATED_SKILLS = {
    "data_science": {
        "python": ["pandas", "numpy", "matplotlib", "seaborn", "plotly", "scipy", 
                    "jupyter", "streamlit", "data cleaning", "data wrangling"],
        "r": ["ggplot2", "dplyr", "tidyverse", "shiny", "caret", "statistical analysis"],
        "sql": ["database design", "joins", "stored procedures", "indexing", "query optimization"],
        "pandas": ["numpy", "data cleaning", "data wrangling", "csv processing", "dataframe"],
        "numpy": ["scipy", "linear algebra", "array operations"],
        "data analysis": ["excel", "tableau", "power bi", "statistics", "pivot tables", "eda"],
        "data visualization": ["matplotlib", "seaborn", "plotly", "tableau", "power bi", "d3.js"],
        "tableau": ["power bi", "data visualization", "dashboards", "business intelligence"],
        "power bi": ["tableau", "data visualization", "dashboards", "dax", "business intelligence"],
        "big data": ["hadoop", "spark", "hive", "kafka", "databricks", "data pipeline"],
        "spark": ["hadoop", "databricks", "pyspark", "data pipeline", "distributed computing"],
        "excel": ["pivot tables", "vlookup", "macros", "data analysis", "power query"],
        "statistics": ["hypothesis testing", "regression", "probability", "statistical analysis"],
    },
    "machine_learning": {
        "python": ["scikit-learn", "tensorflow", "keras", "pytorch", "numpy", "pandas",
                    "jupyter", "model evaluation"],
        "machine learning": ["scikit-learn", "xgboost", "lightgbm", "feature engineering",
                             "model evaluation", "cross validation", "hyperparameter tuning",
                             "regression", "classification", "clustering", "random forest", "svm"],
        "deep learning": ["tensorflow", "keras", "pytorch", "cnn", "rnn", "lstm",
                          "transformers", "gan", "neural networks", "transfer learning"],
        "tensorflow": ["keras", "tensorboard", "tflite", "neural networks", "gpu computing"],
        "keras": ["tensorflow", "neural networks", "model training", "callbacks"],
        "pytorch": ["torchvision", "cuda", "neural networks", "transformers", "autograd"],
        "scikit-learn": ["xgboost", "lightgbm", "feature engineering", "model evaluation",
                         "pipeline", "grid search"],
        "nlp": ["nltk", "spacy", "transformers", "huggingface", "bert", "gpt",
                "word embeddings", "text classification", "sentiment analysis",
                "named entity recognition", "tokenization"],
        "computer vision": ["opencv", "cnn", "image processing", "object detection", "yolo",
                            "image segmentation", "transfer learning", "data augmentation"],
        "opencv": ["image processing", "video processing", "object detection", "face detection"],
        "data analysis": ["pandas", "numpy", "feature engineering", "eda", "data preprocessing"],
    },
    "web_frontend": {
        "javascript": ["react", "angular", "vue", "jquery", "typescript", "es6",
                        "dom manipulation", "event handling", "promises", "async/await"],
        "typescript": ["react", "angular", "type safety", "interfaces", "generics"],
        "react": ["redux", "react router", "next.js", "hooks", "jsx", "material ui",
                  "styled components", "react testing library", "context api"],
        "angular": ["rxjs", "ngrx", "typescript", "angular material", "routing",
                     "forms", "pipes", "directives"],
        "vue": ["vuex", "pinia", "vue router", "nuxt.js", "vuetify", "composition api"],
        "next.js": ["react", "typescript", "ssr", "ssg", "api routes", "vercel"],
        "html": ["semantic html", "accessibility", "seo", "forms", "html5 apis"],
        "css": ["sass", "less", "flexbox", "grid", "responsive design", "animations",
                "bootstrap", "tailwind", "media queries"],
        "bootstrap": ["responsive design", "grid system", "components", "sass"],
        "tailwind": ["utility classes", "responsive design", "custom configuration"],
        "webpack": ["babel", "bundling", "code splitting", "tree shaking", "hot reload"],
        "redux": ["react", "state management", "middleware", "thunk", "saga"],
    },
    "web_backend": {
        "python": ["django", "flask", "fastapi", "sqlalchemy", "celery", "gunicorn",
                    "rest api", "authentication"],
        "java": ["spring", "spring boot", "hibernate", "maven", "gradle", "jpa",
                 "servlets", "rest api", "microservices"],
        "javascript": ["node.js", "express", "rest api", "jwt", "passport"],
        "node.js": ["express", "mongodb", "mongoose", "socket.io", "jwt", "rest api",
                     "graphql", "pm2", "passport", "middleware"],
        "express": ["middleware", "routing", "rest api", "jwt", "cors", "body parser"],
        "django": ["django rest framework", "celery", "orm", "templates", "gunicorn", "nginx"],
        "flask": ["sqlalchemy", "jinja2", "rest api", "marshmallow", "gunicorn"],
        "fastapi": ["pydantic", "uvicorn", "sqlalchemy", "async", "swagger", "oauth2"],
        "spring boot": ["spring security", "jpa", "hibernate", "rest api", "microservices",
                         "kafka", "docker"],
        "rest api": ["http methods", "json", "swagger", "postman", "api design", "versioning"],
        "graphql": ["apollo", "schema", "resolvers", "mutations", "queries"],
        "microservices": ["docker", "kubernetes", "api gateway", "service discovery",
                          "message queue", "event driven"],
        "php": ["laravel", "wordpress", "symfony", "composer", "mysql"],
        "ruby": ["ruby on rails", "rspec", "sidekiq", "activerecord"],
    },
    "mobile_development": {
        "android": ["kotlin", "java", "jetpack compose", "room", "retrofit",
                     "firebase", "material design", "xml layouts", "navigation"],
        "ios": ["swift", "swiftui", "uikit", "xcode", "core data", "cocoapods"],
        "flutter": ["dart", "firebase", "bloc", "provider", "material design",
                     "widgets", "state management", "riverpod"],
        "react native": ["react", "javascript", "expo", "redux", "navigation",
                          "native modules", "firebase"],
        "kotlin": ["android", "coroutines", "jetpack compose", "room", "retrofit", "gradle"],
        "swift": ["ios", "swiftui", "uikit", "xcode", "core data"],
        "dart": ["flutter", "firebase", "bloc", "provider"],
        "java": ["android", "xml layouts", "gradle", "material design"],
    },
    "devops_cloud": {
        "docker": ["containers", "docker compose", "dockerfile", "kubernetes",
                    "ci/cd", "container orchestration", "registry"],
        "kubernetes": ["helm", "kubectl", "pods", "services", "deployments",
                        "ingress", "container orchestration"],
        "aws": ["ec2", "s3", "lambda", "rds", "dynamodb", "iam", "vpc",
                "cloudformation", "sqs", "sns", "ecs", "api gateway"],
        "azure": ["azure devops", "azure functions", "blob storage",
                   "active directory", "aks", "app service"],
        "google cloud": ["compute engine", "cloud storage", "bigquery",
                          "cloud functions", "gke", "firebase", "cloud run"],
        "linux": ["bash", "shell scripting", "system administration", "cron",
                   "networking", "permissions", "ssh"],
        "jenkins": ["ci/cd", "pipeline", "groovy", "automation", "plugins"],
        "terraform": ["infrastructure as code", "provisioning", "modules", "state management"],
        "ansible": ["playbooks", "automation", "configuration management", "inventory"],
        "git": ["github", "gitlab", "bitbucket", "branching", "pull requests", "code review"],
        "ci/cd": ["jenkins", "github actions", "gitlab ci", "automated testing", "deployment"],
    },
    "database": {
        "mysql": ["sql", "database design", "normalization", "indexing", "stored procedures",
                   "joins", "triggers", "replication"],
        "postgresql": ["sql", "database design", "indexing", "jsonb", "extensions",
                        "partitioning", "full-text search"],
        "mongodb": ["nosql", "mongoose", "aggregation pipeline", "indexing",
                     "document database", "atlas", "sharding"],
        "redis": ["caching", "pub/sub", "session management", "queues", "in-memory database"],
        "sql": ["database design", "normalization", "joins", "indexing", "query optimization",
                "stored procedures", "views", "transactions"],
        "firebase": ["firestore", "real-time database", "authentication", "cloud functions",
                      "hosting"],
        "elasticsearch": ["full-text search", "kibana", "logstash", "elk stack", "indexing"],
    },
    "embedded_iot": {
        "c": ["embedded systems", "microcontroller", "memory management", "pointers",
              "data structures", "rtos", "interrupts"],
        "c++": ["oop", "stl", "embedded systems", "qt", "real-time systems"],
        "arduino": ["sensors", "actuators", "serial communication", "iot", "prototyping"],
        "raspberry pi": ["linux", "gpio", "python", "iot", "sensors"],
        "matlab": ["simulink", "signal processing", "image processing", "control systems"],
        "python": ["raspberry pi", "mqtt", "serial communication", "automation"],
    }
}


# ============================================================
# DOMAIN DETECTION FUNCTION
# ============================================================

def detect_domains(resume_skills, resume_text=""):
    """
    Analyzes resume skills AND resume text to detect the candidate's domain(s).
    Returns a dict with domain names and confidence scores.
    """
    resume_skills_lower = set([s.lower() for s in resume_skills])
    resume_text_lower = resume_text.lower()
    
    domain_scores = {}
    
    for domain, indicators in DOMAIN_INDICATORS.items():
        score = 0
        
        # Check skill matches (each skill match = 2 points)
        skill_matches = resume_skills_lower.intersection(set(indicators["skills"]))
        score += len(skill_matches) * 2
        
        # Check text keyword matches (each keyword match = 1 point)
        for keyword in indicators["text_keywords"]:
            if keyword in resume_text_lower:
                score += 1
        
        if score > 0:
            domain_scores[domain] = score
    
    return domain_scores


def get_smart_suggestions(resume_skills, resume_text=""):
    """
    Smart AI function that:
    1. Reads the resume and detects domain(s)
    2. Only suggests skills relevant to detected domain(s)
    3. Filters out skills already in the resume
    4. Groups suggestions by parent skill for clear UI display
    
    Returns:
        {
            "detected_domains": ["data_science", "machine_learning"],
            "suggestions": {
                "python": ["pandas", "numpy", "scikit-learn"],
                "machine learning": ["xgboost", "feature engineering"]
            }
        }
    """
    domain_scores = detect_domains(resume_skills, resume_text)
    
    if not domain_scores:
        return {"detected_domains": [], "suggestions": {}}
    
    # Sort by score descending - pick top domains (score > 2 or top 3)
    sorted_domains = sorted(domain_scores.items(), key=lambda x: x[1], reverse=True)
    
    # Take domains with meaningful scores (at least 2 points)
    # and limit to top 3 to keep suggestions focused
    active_domains = [d for d, s in sorted_domains if s >= 2][:3]
    
    if not active_domains:
        # If no domain has >2, take the top one at least
        active_domains = [sorted_domains[0][0]]
    
    resume_skills_lower = set([s.lower() for s in resume_skills])
    suggestions = {}
    seen_suggestions = set()  # Avoid duplicate suggestions across domains
    
    for domain in active_domains:
        domain_skills = DOMAIN_RELATED_SKILLS.get(domain, {})
        
        for skill in resume_skills:
            skill_lower = skill.lower()
            if skill_lower in domain_skills:
                related = domain_skills[skill_lower]
                # Filter out: already in resume, already suggested, and the skill itself
                new_related = [
                    s for s in related 
                    if s.lower() not in resume_skills_lower 
                    and s.lower() not in seen_suggestions
                ]
                
                if new_related:
                    if skill not in suggestions:
                        suggestions[skill] = []
                    suggestions[skill].extend(new_related)
                    seen_suggestions.update([s.lower() for s in new_related])
    
    # Format domain names nicely for display
    domain_display_names = {
        "data_science": "📊 Data Science & Analytics",
        "machine_learning": "🧠 Machine Learning & AI",
        "web_frontend": "🎨 Frontend Web Development",
        "web_backend": "⚙️ Backend Development",
        "mobile_development": "📱 Mobile App Development",
        "devops_cloud": "☁️ DevOps & Cloud",
        "database": "🗄️ Database & Storage",
        "cybersecurity": "🔒 Cybersecurity",
        "embedded_iot": "🔌 Embedded Systems & IoT"
    }
    
    detected_display = [domain_display_names.get(d, d) for d in active_domains]
    
    return {
        "detected_domains": active_domains,
        "detected_domains_display": detected_display,
        "suggestions": suggestions
    }


# ============================================================
# BONUS KEYWORDS (for extra scoring)
# ============================================================

BONUS_KEYWORDS = {
    "certifications": [
        "certified", "certification", "certificate", "aws certified",
        "azure certified", "google certified", "pmp", "scrum master",
        "cissp", "comptia", "oracle certified", "cisco certified",
        "itil", "six sigma", "togaf", "professional certificate",
        "coursera", "udemy", "edx", "nptel"
    ],
    "achievements": [
        "award", "winner", "first place", "hackathon", "competition",
        "medal", "honor", "distinction", "scholarship", "topper",
        "rank", "published", "patent", "research paper", "conference",
        "speaker", "gold medal", "silver medal", "best project"
    ],
    "experience_indicators": [
        "years of experience", "year experience", "internship", "intern",
        "worked at", "experience in", "professional experience",
        "work experience", "industry experience", "freelance",
        "contract", "full-time", "part-time", "co-op"
    ],
    "extracurricular": [
        "volunteer", "volunteering", "community", "club", "society",
        "president", "vice president", "secretary", "treasurer",
        "organizer", "coordinator", "mentor", "mentoring",
        "open source", "contribution", "nss", "ncc", "sports",
        "cultural", "technical fest", "event management",
        "student council", "placement coordinator"
    ],
    "soft_skills": [
        "leadership", "communication", "teamwork", "problem solving",
        "critical thinking", "time management", "adaptability",
        "presentation", "public speaking", "collaboration",
        "negotiation", "conflict resolution", "creativity"
    ]
}
