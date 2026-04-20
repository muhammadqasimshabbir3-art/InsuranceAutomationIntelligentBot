# Inhuman Insurance Robot

**Automate insurance workflows with this RPA solution for processing traffic data and managing Jira integration**

*We recommend that you open this README in another tab as you set up the project. You can [watch our video](https://youtu.be/0ocf7u76WSo) for a full demo of all the steps in this tutorial.*

---

## Project Setup

### Prerequisites
- Python 3.10+
- Conda (for environment management)
- Bitwarden CLI (for secure credential management)
- Jira access (for integration)

### Clone the Repository

1. Click **Source** on the left side in Bitbucket.
2. Click the **Clone** button.
3. Copy the repository URL.
4. Open your terminal and run:
   ```bash
   git clone <repository-url>
   cd insuranebot
   ```

### Set Up Environment

1. Create and activate the conda environment:
   ```bash
   conda env create -f conda.yaml
   conda activate insuranebot
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   pip install -r requirements-dev.txt
   ```

3. Configure environment variables in `.env`:
   ```env
   # Jira Configuration
   JIRA_SERVER=https://your-jira-instance.atlassian.net
   JIRA_USERNAME=your-email@example.com
   JIRA_API_TOKEN=your-api-token
   ```

## Project Structure

```
insuranebot/
├── constants/       # Application constants
├── libraries/       # Reusable components
├── models/          # Data models
├── services/        # Business logic
├── tests/           # Test files
├── workflow/        # Main workflows
└── workflows/       # Additional workflows
```

## Running Tests

```bash
pytest --cov
```

## Contributing

1. Create a feature branch:
   ```bash
   git checkout -b feature/your-feature-name
   ```
2. Make your changes and commit them:
   ```bash
   git add .
   git commit -m "Add your commit message"
   ```
3. Push your changes and create a pull request.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

*Need help? Contact the project maintainers for assistance.*