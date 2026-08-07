# INSTRUCTION.md - Getting Started with AI Markdown Studio

A complete, beginner-friendly guide to installing, running, and deploying AI Markdown Studio - no prior experience assumed.

---

## 1. Install Python

AI Markdown Studio requires **Python 3.13 or newer**.

1. Go to [python.org/downloads](https://www.python.org/downloads/).
2. Download the installer for your operating system.
3. **Windows:** during install, check the box **"Add python.exe to PATH"** before clicking Install.
4. **macOS:** you can also install via Homebrew: `brew install python@3.13`.
5. Confirm the install by opening a terminal (Command Prompt, PowerShell, or Terminal.app) and running:
   ```bash
   python --version
   ```
   (On macOS/Linux this may be `python3 --version`.)

## 2. Install Git

1. Go to [git-scm.com/downloads](https://git-scm.com/downloads) and install Git for your OS.
2. Confirm with:
   ```bash
   git --version
   ```

## 3. Install Visual Studio Code (optional but recommended)

1. Download from [code.visualstudio.com](https://code.visualstudio.com/).
2. Install the **Python** extension from the Extensions panel for syntax highlighting and debugging support.

## 4. Get the Project

```bash
git clone https://github.com/your-username/ai-markdown-studio.git
cd ai-markdown-studio
```

Or download and unzip the project folder, then open a terminal inside it.

## 5. Create a Virtual Environment

A virtual environment keeps this project's dependencies separate from the rest of your system.

```bash
python -m venv venv
```

Activate it:

- **Windows (Command Prompt):** `venv\Scripts\activate.bat`
- **Windows (PowerShell):** `venv\Scripts\Activate.ps1`
- **macOS / Linux:** `source venv/bin/activate`

You'll know it worked when your terminal prompt starts with `(venv)`.

## 6. Install Dependencies

```bash
pip install -r requirements.txt
```

This installs FastAPI, Uvicorn, SQLAlchemy, and everything else the app needs.

## 7. Set API Keys (Optional)

AI Markdown Studio works **without any API key** - it uses professional built-in templates automatically. To enable AI-written content:

1. Copy the example environment file:
   ```bash
   cp .env.example .env        # Windows: copy .env.example .env
   ```
2. Open `.env` in a text editor.
3. Get an API key:
   - **OpenAI:** [platform.openai.com/api-keys](https://platform.openai.com/api-keys)
   - **Anthropic (optional):** [console.anthropic.com](https://console.anthropic.com/)
   - **Gemini (optional):** [aistudio.google.com/apikey](https://aistudio.google.com/apikey)
4. Paste the key into the matching variable, e.g. `OPENAI_API_KEY=sk-...`.
5. Set `AI_PROVIDER=openai` (or `anthropic` / `gemini`) to choose which one is active.
6. Save the file. **Never commit `.env` to GitHub** - it's already excluded via `.gitignore`.

## 8. Run the App Locally

```bash
uvicorn app:app --reload
```

Open your browser to **http://localhost:3003**. You should see the AI Markdown Studio landing page.

> **Shortcut:** instead of steps 5-8, you can double-click **`Start App.bat`** (Windows) or **`Start App (Mac).command`** (macOS) - they automate the virtual environment, dependency install, and launch for you.

## 9. Deploy to Render

1. Push your project to a GitHub repository.
2. Sign in at [render.com](https://render.com) and click **New -> Blueprint**.
3. Connect your GitHub repo - Render will detect `render.yaml` and configure the service automatically.
   - If configuring manually instead: Build command `pip install -r requirements.txt`, Start command `uvicorn app:app --host 0.0.0.0 --port $PORT`.
4. In the Render dashboard, add your `OPENAI_API_KEY` (and any others) under **Environment**.
5. Click **Deploy**. Once live, visit `https://your-app.onrender.com/api/health` to confirm it's running.

## 10. Deploy to Railway

1. Push your project to a GitHub repository.
2. Sign in at [railway.app](https://railway.app) and click **New Project -> Deploy from GitHub repo**.
3. Railway reads `railway.json` automatically for the build and start commands.
4. Add your environment variables (from `.env.example`) in the **Variables** tab.
5. Once deployed, visit `https://your-app.up.railway.app/api/health` to confirm it's running.

## 11. Troubleshooting

| Problem | Solution |
|---|---|
| `python: command not found` | Reinstall Python and make sure it was added to PATH. On macOS/Linux try `python3` instead. |
| `Port already in use` | Stop whatever else is using port 3003, or run `uvicorn app:app --port 8001`. |
| Dependencies fail to install | Re-run `pip install --upgrade pip` then `pip install -r requirements.txt` again. |
| AI generation always uses the offline template | Confirm `OPENAI_API_KEY` (or your chosen provider's key) is set in `.env` and that `AI_PROVIDER` matches. Restart the server after editing `.env`. |
| PDF export fails | Confirm `xhtml2pdf` installed correctly (`pip show xhtml2pdf`); some minimal Linux images need `pip install --no-cache-dir -r requirements.txt` re-run. |
| Blank page / 500 error after deploy | Check your platform's build logs; most often a missing environment variable or a build command typo. |
| Database resets after each deploy (Render) | Attach a persistent disk (see `render.yaml`'s `disk` section) so `data/markdown_studio.db` survives restarts. |

Still stuck? Open an issue on the project's GitHub repository with the exact error message and the step you were on.
