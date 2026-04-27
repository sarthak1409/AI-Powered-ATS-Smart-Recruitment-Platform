# Comprehensive list of technical skills for matching
SKILL_DB = {
    # Programming Languages
    "python", "java", "c++", "c", "c#", "ruby", "php", "javascript", "typescript", "swift", "kotlin", "go", "golang", "rust", "scala", "r", "perl", "dart", "matlab", "shell", "bash", "html", "css", "sql", "nosql",
    
    # Web Frameworks & Libraries
    "react", "react.js", "angular", "vue", "vue.js", "node.js", "nodejs", "express", "express.js", "django", "flask", "fastapi", "spring", "spring boot", "laravel", "ruby on rails", "asp.net", "jquery", "bootstrap", "tailwind", "redux", "graphql", "next.js", "nuxt.js",
    
    # Data Science & AI
    "machine learning", "deep learning", "nlp", "computer vision", "tensorflow", "keras", "pytorch", "scikit-learn", "sklearn", "pandas", "numpy", "matplotlib", "seaborn", "opencv", "nltk", "spacy", "huggingface", "transformers", "data analysis", "data visualization", "tableau", "power bi", "big data", "hadoop", "spark", "databricks",
    
    # databases
    "mysql", "postgresql", "postgres", "mongodb", "sqlite", "oracle", "sql server", "redis", "cassandra", "elasticsearch", "dynamodb", "mariadb", "firebase",
    
    # DevOps & Cloud
    "aws", "amazon web services", "azure", "google cloud", "gcp", "docker", "kubernetes", "k8s", "jenkins", "gitlab ci", "github actions", "circleci", "travis ci", "terraform", "ansible", "chef", "puppet", "linux", "unix", "ubuntu", "nginx", "apache",
    
    # Mobile
    "android", "ios", "flutter", "react native", "xamarin", "ionic",
    
    # Tools & Concepts
    "git", "github", "gitlab", "bitbucket", "jira", "confluence", "agile", "scrum", "kanban", "waterfall", "sdlc", "rest api", "soap", "json", "xml", "microservices", "serverless", "oop", "object oriented programming", "algorithms", "data structures", "system design", "testing", "selenium", "jest", "mocha", "pytest", "junit",
    
    "communication", "teamwork", "leadership", "problem solving", "critical thinking", "collaboration", "time management", "adaptability", "mentoring", "presentation", "analytical"
}

# Skill Normalization Map (Alias -> Canonical)
SKILL_ALIASES = {
    # Variations to Canonical
    "react.js": "react",
    "reactjs": "react",
    "vue.js": "vue",
    "vuejs": "vue",
    "node.js": "node.js", 
    "nodejs": "node.js",
    "express.js": "express",
    "expressjs": "express",
    "golang": "go",
    "amazon web services": "aws",
    "gcp": "google cloud",
    "k8s": "kubernetes",
    "ml": "machine learning",
    "ai": "artificial intelligence",
    "dl": "deep learning",
    "cv": "computer vision",
    "postgres": "postgresql",
    "js": "javascript",
    "ts": "typescript",
    
    # OOP concepts
    "oops": "oop",
    "object oriented programming": "oop",
    "object-oriented programming": "oop",
    
    # Other common aliases
    "sklearn": "scikit-learn",
    "cpp": "c++",
    "dotnet": ".net",
    "c#": "c#", # Ensure special chars map if cleaned poorly (though we fixed cleaning)
}