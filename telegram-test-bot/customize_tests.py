#!/usr/bin/env python3
"""
Test Task Customization Script
This script helps you customize the test tasks, questions, and categories for your bot.
"""

import json
import os
from datetime import datetime

class TestCustomizer:
    def __init__(self):
        self.config_file = "custom_tests.json"
        self.load_config()
    
    def load_config(self):
        """Load existing configuration or create default."""
        if os.path.exists(self.config_file):
            with open(self.config_file, 'r', encoding='utf-8') as f:
                self.config = json.load(f)
        else:
            self.config = self.get_default_config()
            self.save_config()
    
    def get_default_config(self):
        """Get default configuration."""
        return {
            "categories": [
                {
                    "name": "Frontend Development",
                    "description": "Web frontend development tasks",
                    "difficulty_levels": ["Junior", "Middle", "Senior"],
                    "tasks": [
                        {
                            "title": "React Todo App",
                            "difficulty": "Junior",
                            "description": "Create a simple todo application using React",
                            "requirements": [
                                "Use React hooks (useState, useEffect)",
                                "Add, delete, and mark todos as complete",
                                "Persist data in localStorage",
                                "Responsive design"
                            ],
                            "expected_deliverables": [
                                "Working React application",
                                "GitHub repository with README",
                                "Live demo URL"
                            ],
                            "estimated_time": 4,
                            "technologies": ["React", "JavaScript", "CSS", "HTML"],
                            "bonus_points": "Add filtering (all/active/completed) and dark mode"
                        },
                        {
                            "title": "E-commerce Product Page",
                            "difficulty": "Middle",
                            "description": "Build a product page for an e-commerce website",
                            "requirements": [
                                "Product image gallery with thumbnails",
                                "Add to cart functionality",
                                "Product reviews and ratings",
                                "Responsive design for mobile",
                                "Product variants (size, color)"
                            ],
                            "expected_deliverables": [
                                "Complete product page",
                                "Shopping cart functionality",
                                "Mobile-responsive design",
                                "GitHub repository"
                            ],
                            "estimated_time": 8,
                            "technologies": ["React", "TypeScript", "CSS", "API Integration"],
                            "bonus_points": "Add wishlist functionality and product recommendations"
                        }
                    ]
                },
                {
                    "name": "Backend Development",
                    "description": "Server-side development tasks",
                    "difficulty_levels": ["Junior", "Middle", "Senior"],
                    "tasks": [
                        {
                            "title": "REST API for Blog",
                            "difficulty": "Junior",
                            "description": "Create a REST API for a blog system",
                            "requirements": [
                                "CRUD operations for posts",
                                "User authentication",
                                "Database integration",
                                "Input validation"
                            ],
                            "expected_deliverables": [
                                "Working API endpoints",
                                "Database schema",
                                "API documentation",
                                "GitHub repository"
                            ],
                            "estimated_time": 6,
                            "technologies": ["Node.js", "Express", "MongoDB/PostgreSQL", "JWT"],
                            "bonus_points": "Add comment system and user roles"
                        }
                    ]
                },
                {
                    "name": "Full Stack Development",
                    "description": "Complete web applications",
                    "difficulty_levels": ["Middle", "Senior"],
                    "tasks": [
                        {
                            "title": "Task Management App",
                            "difficulty": "Middle",
                            "description": "Build a full-stack task management application",
                            "requirements": [
                                "User authentication and authorization",
                                "Create, edit, delete tasks",
                                "Task categories and priorities",
                                "Real-time updates",
                                "File attachments"
                            ],
                            "expected_deliverables": [
                                "Complete web application",
                                "Database design",
                                "API documentation",
                                "Deployment instructions"
                            ],
                            "estimated_time": 12,
                            "technologies": ["React", "Node.js", "Express", "MongoDB", "Socket.io"],
                            "bonus_points": "Add team collaboration and project management features"
                        }
                    ]
                }
            ],
            "questions": {
                "personal_info": [
                    "What is your full name?",
                    "What is your email address?",
                    "What is your phone number?",
                    "How many years of experience do you have?",
                    "What is your current job position?",
                    "What company do you work for?",
                    "What is your LinkedIn profile URL?",
                    "What is your GitHub profile URL?",
                    "What is your portfolio website URL?"
                ],
                "task_info": [
                    "Please describe the task you completed in detail",
                    "What was your approach to solving this task?",
                    "What technologies did you use?",
                    "How much time did you spend on this task?",
                    "What challenges did you face?",
                    "What improvements would you suggest?",
                    "What is your Git repository URL?",
                    "What is your live demo URL?"
                ],
                "optional": [
                    "Would you like to upload any files?",
                    "Do you have any additional comments?"
                ]
            },
            "scoring_criteria": {
                "code_quality": {
                    "weight": 25,
                    "description": "Code organization, readability, and best practices"
                },
                "functionality": {
                    "weight": 30,
                    "description": "Does the solution work as expected"
                },
                "user_experience": {
                    "weight": 20,
                    "description": "UI/UX design and usability"
                },
                "documentation": {
                    "weight": 15,
                    "description": "README, comments, and documentation"
                },
                "bonus_features": {
                    "weight": 10,
                    "description": "Extra features and improvements"
                }
            }
        }
    
    def save_config(self):
        """Save configuration to file."""
        with open(self.config_file, 'w', encoding='utf-8') as f:
            json.dump(self.config, f, indent=2, ensure_ascii=False)
    
    def add_category(self):
        """Add a new task category."""
        print("\n📂 Adding New Category")
        print("=" * 30)
        
        name = input("Category name: ")
        description = input("Category description: ")
        difficulties = input("Difficulty levels (comma-separated): ").split(',')
        difficulties = [d.strip() for d in difficulties]
        
        category = {
            "name": name,
            "description": description,
            "difficulty_levels": difficulties,
            "tasks": []
        }
        
        self.config["categories"].append(category)
        self.save_config()
        print(f"✅ Category '{name}' added successfully!")
    
    def add_task(self):
        """Add a new task to a category."""
        print("\n📝 Adding New Task")
        print("=" * 30)
        
        # Show categories
        print("Available categories:")
        for i, cat in enumerate(self.config["categories"]):
            print(f"{i+1}. {cat['name']}")
        
        try:
            cat_index = int(input("Select category (number): ")) - 1
            category = self.config["categories"][cat_index]
        except (ValueError, IndexError):
            print("❌ Invalid category selection")
            return
        
        # Get task details
        title = input("Task title: ")
        difficulty = input(f"Difficulty ({', '.join(category['difficulty_levels'])}): ")
        description = input("Task description: ")
        
        print("Requirements (one per line, empty line to finish):")
        requirements = []
        while True:
            req = input("> ")
            if not req:
                break
            requirements.append(req)
        
        print("Expected deliverables (one per line, empty line to finish):")
        deliverables = []
        while True:
            deliv = input("> ")
            if not deliv:
                break
            deliverables.append(deliv)
        
        estimated_time = int(input("Estimated time (hours): "))
        technologies = input("Technologies (comma-separated): ").split(',')
        technologies = [t.strip() for t in technologies]
        bonus_points = input("Bonus points (optional): ")
        
        task = {
            "title": title,
            "difficulty": difficulty,
            "description": description,
            "requirements": requirements,
            "expected_deliverables": deliverables,
            "estimated_time": estimated_time,
            "technologies": technologies,
            "bonus_points": bonus_points if bonus_points else None
        }
        
        category["tasks"].append(task)
        self.save_config()
        print(f"✅ Task '{title}' added to '{category['name']}' successfully!")
    
    def customize_questions(self):
        """Customize the questions asked to candidates."""
        print("\n❓ Customizing Questions")
        print("=" * 30)
        
        print("Current personal info questions:")
        for i, q in enumerate(self.config["questions"]["personal_info"]):
            print(f"{i+1}. {q}")
        
        print("\nOptions:")
        print("1. Add new question")
        print("2. Remove question")
        print("3. Edit question")
        print("4. Back to main menu")
        
        choice = input("Select option: ")
        
        if choice == "1":
            new_q = input("New question: ")
            self.config["questions"]["personal_info"].append(new_q)
            self.save_config()
            print("✅ Question added!")
        elif choice == "2":
            try:
                index = int(input("Question number to remove: ")) - 1
                removed = self.config["questions"]["personal_info"].pop(index)
                self.save_config()
                print(f"✅ Removed: {removed}")
            except (ValueError, IndexError):
                print("❌ Invalid selection")
        elif choice == "3":
            try:
                index = int(input("Question number to edit: ")) - 1
                new_q = input("New question text: ")
                self.config["questions"]["personal_info"][index] = new_q
                self.save_config()
                print("✅ Question updated!")
            except (ValueError, IndexError):
                print("❌ Invalid selection")
    
    def view_config(self):
        """View current configuration."""
        print("\n📋 Current Configuration")
        print("=" * 30)
        
        print(f"Categories: {len(self.config['categories'])}")
        for cat in self.config["categories"]:
            print(f"\n📂 {cat['name']}")
            print(f"   Description: {cat['description']}")
            print(f"   Difficulties: {', '.join(cat['difficulty_levels'])}")
            print(f"   Tasks: {len(cat['tasks'])}")
            
            for task in cat["tasks"]:
                print(f"     • {task['title']} ({task['difficulty']})")
        
        print(f"\nQuestions: {len(self.config['questions']['personal_info'])} personal info questions")
        print(f"Scoring criteria: {len(self.config['scoring_criteria'])} criteria")
    
    def export_to_env_format(self):
        """Export categories to .env format."""
        print("\n📤 Exporting to .env format")
        print("=" * 30)
        
        categories = [cat["name"] for cat in self.config["categories"]]
        difficulties = set()
        for cat in self.config["categories"]:
            difficulties.update(cat["difficulty_levels"])
        
        env_content = f"""# Task Categories (comma-separated)
TASK_CATEGORIES={','.join(categories)}

# Task Difficulty Levels (comma-separated)
DIFFICULTY_LEVELS={','.join(sorted(difficulties))}
"""
        
        with open("custom_env_settings.txt", "w", encoding="utf-8") as f:
            f.write(env_content)
        
        print("✅ Exported to custom_env_settings.txt")
        print("Copy these lines to your .env file to update categories and difficulties")
    
    def run(self):
        """Run the customization interface."""
        while True:
            print("\n🤖 Test Task Customization")
            print("=" * 30)
            print("1. View current configuration")
            print("2. Add new category")
            print("3. Add new task")
            print("4. Customize questions")
            print("5. Export to .env format")
            print("6. Exit")
            
            choice = input("\nSelect option: ")
            
            if choice == "1":
                self.view_config()
            elif choice == "2":
                self.add_category()
            elif choice == "3":
                self.add_task()
            elif choice == "4":
                self.customize_questions()
            elif choice == "5":
                self.export_to_env_format()
            elif choice == "6":
                print("👋 Goodbye!")
                break
            else:
                print("❌ Invalid option")

if __name__ == "__main__":
    customizer = TestCustomizer()
    customizer.run()
