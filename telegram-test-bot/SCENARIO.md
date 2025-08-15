# Telegram Test Task Collection Bot - Complete Scenario

## Overview

This document outlines the complete user journey and functionality of the Telegram Test Task Collection Bot, designed to streamline the process of collecting and reviewing test assignments from job candidates.

## Bot Architecture

### Core Components
- **Database Service**: SQLite-based storage for candidates, submissions, and tasks
- **File Service**: Handles file uploads and storage
- **Notification Service**: Manages all bot communications
- **State Manager**: Tracks conversation flow and user sessions
- **Validation System**: Ensures data quality and security

### Key Features
- Multi-step conversation flow for data collection
- File upload support (documents, photos)
- Admin review panel with scoring system
- Real-time notifications
- Comprehensive logging and error handling

## User Scenarios

### Scenario 1: New Candidate Submits Test Task

#### Step 1: Initial Contact
1. **Candidate starts bot**: Sends `/start` to the bot
2. **Welcome message**: Bot sends personalized welcome message
3. **Main menu**: Bot presents options (Submit Task, Check Status, Help)

#### Step 2: Begin Submission Process
1. **Candidate selects**: "📝 Submit Test Task"
2. **Bot response**: "Let's start your test task submission! First, I need to collect some information about you. Please enter your full name:"

#### Step 3: Personal Information Collection
The bot collects the following information through a guided conversation:

**Name Collection**
- Candidate enters: "John Doe"
- Validation: ✅ Valid name format
- Bot response: "📧 Please enter your email address:"

**Email Collection**
- Candidate enters: "john.doe@example.com"
- Validation: ✅ Valid email format
- Bot response: "📱 Please enter your phone number:"

**Phone Collection**
- Candidate enters: "+1-555-123-4567"
- Validation: ✅ Valid phone format
- Bot response: "💼 How many years of experience do you have? (Enter a number):"

**Experience Collection**
- Candidate enters: "3"
- Validation: ✅ Valid number (0-50)
- Bot response: "👔 What is your current job position? (e.g., 'Software Engineer', 'Frontend Developer'):"

**Position Collection**
- Candidate enters: "Frontend Developer"
- Bot response: "🏢 What company do you work for? (Enter 'None' if not applicable):"

**Company Collection**
- Candidate enters: "TechCorp Inc"
- Bot response: "🔗 Please enter your LinkedIn profile URL (or 'None' if not applicable):"

**LinkedIn Collection**
- Candidate enters: "https://linkedin.com/in/johndoe"
- Validation: ✅ Valid LinkedIn URL
- Bot response: "🐙 Please enter your GitHub profile URL (or 'None' if not applicable):"

**GitHub Collection**
- Candidate enters: "https://github.com/johndoe"
- Validation: ✅ Valid GitHub URL
- Bot response: "🌐 Please enter your portfolio website URL (or 'None' if not applicable):"

**Portfolio Collection**
- Candidate enters: "https://johndoe.dev"
- Validation: ✅ Valid URL
- Bot response: Category selection menu

#### Step 4: Task Information Collection

**Category Selection**
- Bot presents: Inline keyboard with task categories
- Candidate selects: "Frontend"
- Bot response: Difficulty selection menu

**Difficulty Selection**
- Bot presents: Inline keyboard with difficulty levels
- Candidate selects: "Middle"
- Bot response: "Now, please describe the task you completed. Be detailed and include: • What the task was about • What you built/implemented • Key features and functionality • Any specific requirements you met"

**Task Description**
- Candidate enters: "I built a responsive e-commerce website using React and Node.js. The application includes user authentication, product catalog, shopping cart functionality, and payment integration with Stripe. Key features include search and filtering, user reviews, and admin dashboard for inventory management."
- Validation: ✅ Detailed description (10+ characters)
- Bot response: "🔧 Now, please describe your approach to solving this task:"

**Solution Approach**
- Candidate enters: "I started by creating wireframes and user stories. Then I set up the React frontend with TypeScript for type safety. I used Redux for state management and implemented responsive design with CSS Grid and Flexbox. For the backend, I created RESTful APIs with Express.js and MongoDB. I implemented JWT authentication and used bcrypt for password hashing. Finally, I integrated Stripe for payments and deployed the app to Heroku."
- Validation: ✅ Detailed approach (10+ characters)
- Bot response: "💻 Please list the technologies you used (comma-separated, e.g., 'React, Node.js, MongoDB'):"

**Technologies Used**
- Candidate enters: "React, TypeScript, Redux, Node.js, Express.js, MongoDB, Stripe, CSS Grid, JWT, bcrypt"
- Validation: ✅ Valid technology list
- Bot response: "⏱️ How many hours did you spend on this task? (Enter a number):"

**Time Spent**
- Candidate enters: "25"
- Validation: ✅ Valid hours (1-200)
- Bot response: "🎯 What challenges did you face while working on this task? (Enter 'None' if no challenges):"

**Challenges Faced**
- Candidate enters: "The main challenge was implementing real-time inventory updates across multiple users. I solved this by using WebSocket connections and implementing optimistic UI updates. Another challenge was handling payment failures gracefully, which I addressed with proper error handling and user feedback."
- Bot response: "💡 What improvements would you suggest for this task? (Enter 'None' if no suggestions):"

**Improvements Suggested**
- Candidate enters: "I would add unit and integration tests, implement caching for better performance, add more comprehensive error handling, and include accessibility features like ARIA labels and keyboard navigation."
- Bot response: "🔗 Please enter your Git repository URL (or 'None' if not applicable):"

**Repository URL**
- Candidate enters: "https://github.com/johndoe/ecommerce-app"
- Validation: ✅ Valid URL
- Bot response: "🌐 Please enter your live demo URL (or 'None' if not applicable):"

**Demo URL**
- Candidate enters: "https://ecommerce-app.herokuapp.com"
- Validation: ✅ Valid URL
- Bot response: File upload instructions

#### Step 5: File Upload
- Bot response: "📁 Now you can upload files related to your submission (code, documentation, screenshots, etc.). Send files one by one, or type 'skip' to continue without uploading files."

**File Upload Process**
1. Candidate uploads: `screenshot1.png` (2MB)
   - Validation: ✅ Valid file type and size
   - Bot response: "✅ Photo uploaded successfully! Do you want to upload another file?"
   - Options: "📁 Upload Another File" or "✅ Done Uploading"

2. Candidate uploads: `project-documentation.pdf` (1.5MB)
   - Validation: ✅ Valid file type and size
   - Bot response: "✅ File 'project-documentation.pdf' uploaded successfully! Do you want to upload another file?"

3. Candidate selects: "✅ Done Uploading"
   - Bot response: Confirmation screen

#### Step 6: Submission Confirmation
Bot displays comprehensive summary:

```
📋 Submission Confirmation

Please review your information before submitting:

📂 Category: Frontend
📊 Difficulty: Middle
📝 Task Description: I built a responsive e-commerce website using React and Node.js...
🔧 Solution Approach: I started by creating wireframes and user stories...
💻 Technologies: React, TypeScript, Redux, Node.js, Express.js, MongoDB, Stripe, CSS Grid, JWT, bcrypt
⏱️ Time Spent: 25 hours
🔗 Repository: https://github.com/johndoe/ecommerce-app
🌐 Demo: https://ecommerce-app.herokuapp.com
📁 Files: 2 file(s) uploaded

Is this information correct?

[✅ Confirm Submission] [✏️ Edit Information]
```

#### Step 7: Final Submission
- Candidate selects: "✅ Confirm Submission"
- Bot response: "🎉 Your submission has been successfully submitted! You'll receive a notification when it's reviewed."
- **Database**: Submission saved with status "pending"
- **Admin notification**: Sent to all admin users

### Scenario 2: Admin Reviews Submission

#### Step 1: Admin Notification
Admin receives notification:
```
🆕 New Submission Received

📋 Submission ID: #1
👤 Candidate: John Doe
📂 Category: Frontend
📊 Difficulty: Middle
⏰ Submitted: 2024-01-15 14:30:25

Use /admin to review this submission.
```

#### Step 2: Access Admin Panel
- Admin sends: `/admin`
- Bot response: Admin panel with statistics and options

#### Step 3: Review Submissions
- Admin selects: "📋 Review Submissions (1)"
- Bot response: List of pending submissions

#### Step 4: Review Specific Submission
- Admin selects: "Review #1"
- Bot displays detailed submission:

```
👀 Reviewing Submission #1

👤 Candidate: John Doe
📂 Category: Frontend
📊 Difficulty: Middle
⏰ Submitted: 2024-01-15 14:30:25

📝 Task Description:
I built a responsive e-commerce website using React and Node.js...

🔧 Solution Approach:
I started by creating wireframes and user stories...

💻 Technologies: React, TypeScript, Redux, Node.js, Express.js, MongoDB, Stripe, CSS Grid, JWT, bcrypt
⏱️ Time Spent: 25 hours

🎯 Challenges: The main challenge was implementing real-time inventory updates...

💡 Improvements: I would add unit and integration tests...

[✅ Approve] [❌ Reject] [🔄 Needs Revision] [🔙 Back to Submissions]
```

#### Step 5: Admin Decision

**Option A: Approve Submission**
- Admin selects: "✅ Approve"
- Bot response: "✅ Submission #1 has been approved!"
- **Database**: Status updated to "approved"
- **Candidate notification**: Sent with approval message

**Option B: Reject Submission**
- Admin selects: "❌ Reject"
- Bot response: "📝 Please provide feedback for the rejection: Explain why the submission was rejected and what could be improved."
- Admin enters: "The submission lacks proper testing and the code quality could be improved. Please add unit tests and refactor the code following best practices."
- Bot response: "❌ Submission #1 has been rejected with feedback."
- **Database**: Status updated to "rejected" with admin notes
- **Candidate notification**: Sent with rejection feedback

**Option C: Request Revision**
- Admin selects: "🔄 Needs Revision"
- Bot response: "📝 Please provide feedback for the revision request: Explain what needs to be changed or improved in the submission."
- Admin enters: "Good work overall, but please add more comprehensive error handling and improve the mobile responsiveness."
- Bot response: "🔄 Submission #1 has been marked for revision with feedback."
- **Database**: Status updated to "needs_revision" with admin notes
- **Candidate notification**: Sent with revision request

**Option D: Score Submission**
- Admin selects: "⭐ Score Submission"
- Bot response: "⭐ Please enter a score for this submission (1-10): 1 = Poor, 5 = Average, 10 = Excellent"
- Admin enters: "8"
- Bot response: "✅ Submission #1 has been scored (8/10) and approved."
- **Database**: Status updated to "approved" with score
- **Candidate notification**: Sent with score and approval

### Scenario 3: Candidate Checks Status

#### Step 1: Check Status
- Candidate sends: `/status`
- Bot response:

```
📋 Your Submissions (1)

1. ✅ #1 - Frontend (Middle)
   Status: Approved
   Submitted: 2024-01-15 14:30
```

#### Step 2: View Detailed Status
- Candidate selects: "Check Status" from main menu
- Bot response: Detailed status with recent submissions

### Scenario 4: Admin Manages System

#### Step 1: View Statistics
- Admin selects: "📊 View Statistics"
- Bot response:

```
📊 Bot Statistics

📋 Submissions:
• Pending Review: 0

👥 Sessions:
• Active Sessions: 1
• State Distribution: {'idle': 1}

⚙️ System:
• Bot Name: Test Task Collection Bot
• Admin Users: 1
• Allowed File Types: pdf, doc, docx, txt, zip
• Max File Size: 20.0MB
```

#### Step 2: Manage Tasks
- Admin selects: "📁 Manage Tasks"
- Bot response: List of available tasks with management options

#### Step 3: Export Data
- Admin selects: "📤 Export Data"
- Bot response: Export functionality (to be implemented)

## Error Handling Scenarios

### Scenario 5: Invalid Input Handling

#### Invalid Email
- Candidate enters: "invalid-email"
- Bot response: "❌ Please enter a valid email address. Please enter your email address:"

#### Invalid File Type
- Candidate uploads: `virus.exe`
- Bot response: "❌ File type not allowed. Allowed types: pdf, doc, docx, txt, zip"

#### File Too Large
- Candidate uploads: `large-video.mp4` (50MB)
- Bot response: "❌ File too large. Maximum size: 20.0MB"

#### Session Timeout
- Candidate leaves bot idle for 24 hours
- Bot response: "👋 Hi John! It's been 24 days since you last interacted with the bot..."

### Scenario 6: Admin Access Control

#### Unauthorized Access
- Non-admin user sends: `/admin`
- Bot response: "❌ Access denied. Admin privileges required."

#### Unauthorized Review
- Non-admin user tries to review submissions
- Bot response: "❌ Access denied. Admin privileges required."

## Technical Implementation Details

### Database Schema
- **candidates**: User information and profiles
- **submissions**: Test task submissions with metadata
- **tasks**: Available test tasks and requirements

### File Storage
- Organized by candidate ID: `data/uploads/{candidate_id}/`
- Unique filenames with timestamps
- File type and size validation

### State Management
- Session-based conversation flow
- Automatic cleanup of inactive sessions
- Persistent data storage

### Security Features
- Input validation and sanitization
- File type restrictions
- Admin access control
- Error handling and logging

## Future Enhancements

### Planned Features
1. **Task Templates**: Pre-defined task templates for different roles
2. **Advanced Analytics**: Detailed submission analytics and reports
3. **Integration**: Webhook support for external systems
4. **Multi-language**: Support for multiple languages
5. **Advanced File Handling**: Support for more file types and cloud storage
6. **Automated Scoring**: AI-powered initial scoring
7. **Team Collaboration**: Multiple admin roles and permissions
8. **Export Features**: CSV/Excel export with filtering options

### Scalability Considerations
- Database optimization for large datasets
- File storage optimization
- Caching mechanisms
- Load balancing for high traffic
- Backup and recovery procedures

This comprehensive scenario demonstrates the full functionality of the Telegram Test Task Collection Bot, providing a seamless experience for both candidates and administrators while maintaining data integrity and security.
