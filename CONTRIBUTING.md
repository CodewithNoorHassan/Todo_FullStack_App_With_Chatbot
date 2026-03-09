# Contributing to TaskMaster

Thank you for your interest in contributing to TaskMaster! This document provides guidelines and instructions for contributing to the project.

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [Development Setup](#development-setup)
- [How to Contribute](#how-to-contribute)
- [Coding Standards](#coding-standards)
- [Commit Guidelines](#commit-guidelines)
- [Pull Request Process](#pull-request-process)
- [Testing](#testing)

## Code of Conduct

- Be respectful and inclusive
- Focus on constructive feedback
- Welcome newcomers and help them learn
- Keep discussions professional and on-topic

## Getting Started

1. Fork the repository
2. Clone your fork: `git clone https://github.com/your-username/TaskMaster.git`
3. Add the upstream remote: `git remote add upstream https://github.com/original-owner/TaskMaster.git`
4. Create a branch: `git checkout -b feature/your-feature-name`

## Development Setup

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
pip install pytest pytest-cov  # For testing
```

### Frontend

```bash
cd frontend
npm install
```

## How to Contribute

### Reporting Bugs

- Use the GitHub issue tracker
- Describe the bug clearly with steps to reproduce
- Include expected vs actual behavior
- Add screenshots if applicable

### Suggesting Features

- Open an issue with the feature request
- Explain the use case and benefits
- Be open to feedback and discussion

### Submitting Code

1. Ensure your code follows the coding standards
2. Write/update tests for your changes
3. Update documentation if needed
4. Create a pull request

## Coding Standards

### Python (Backend)

- Follow [PEP 8](https://pep8.org/) style guide
- Use type hints for function signatures
- Write docstrings for public functions and classes
- Keep functions small and focused
- Use meaningful variable names

Example:
```python
def create_task(
    session: Session,
    user_id: uuid.UUID,
    task_data: TaskCreate
) -> Task:
    """
    Create a new task for the user.

    Args:
        session: Database session
        user_id: ID of the user creating the task
        task_data: Task creation data

    Returns:
        Created task object

    Raises:
        ValueError: If user_id is invalid
    """
    # Implementation
```

### TypeScript/React (Frontend)

- Use TypeScript for all new code
- Follow React best practices
- Use functional components with hooks
- Implement proper error handling
- Write accessible components

Example:
```typescript
interface TaskCardProps {
  task: Task;
  onEdit: (task: Task) => void;
  onDelete: (taskId: string) => void;
}

export const TaskCard: React.FC<TaskCardProps> = ({ task, onEdit, onDelete }) => {
  // Component implementation
};
```

## Commit Guidelines

### Commit Message Format

```
<type>(<scope>): <subject>

<body>

<footer>
```

### Types

- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting, etc.)
- `refactor`: Code refactoring
- `test`: Adding tests
- `chore`: Build/config changes

### Examples

```
feat(auth): add password reset functionality

Implemented password reset flow with email verification.
Added reset password endpoint and email template.

Closes #123
```

```
fix(api): resolve task deletion error

Fixed issue where tasks with dependencies couldn't be deleted.
Added cascade delete for related records.

Fixes #456
```

## Pull Request Process

1. **Before Submitting**
   - Rebase your branch on the latest main
   - Run all tests locally
   - Update documentation
   - Check code formatting

2. **PR Description**
   - Describe the changes clearly
   - Link related issues
   - Include testing instructions
   - Add screenshots if UI changes

3. **Review Process**
   - Address review feedback promptly
   - Keep discussions constructive
   - Update code as needed
   - Request re-review after changes

4. **Merging**
   - PR must be approved by at least one maintainer
   - All CI checks must pass
   - Squash commits if needed
   - Delete branch after merge

## Testing

### Backend Tests

```bash
cd backend
pytest                          # Run all tests
pytest -v                       # Verbose output
pytest --cov=app               # With coverage
pytest tests/test_specific.py  # Specific test file
```

### Frontend Tests

```bash
cd frontend
npm run lint                   # ESLint
npm run type-check            # TypeScript check
npm run build                 # Production build
```

## Documentation

- Update README.md for user-facing changes
- Update API documentation for endpoint changes
- Add inline comments for complex logic
- Keep documentation in sync with code

## Questions?

Feel free to open an issue for any questions or clarifications.

---

Thank you for contributing to TaskMaster! 🎉
