<<<<<<< HEAD
const analyseButton = document.querySelector('#analyse-button');
const resumeButton = document.querySelector('#resume-button');
const progressBar = document.querySelector('#analysis-progress');
const log = document.querySelector('#analysis-log');
=======
const analyseButton = document.getElementById("analyse-button");
const resumeButton = document.getElementById("resume-button");
const progressBar = document.getElementById("analysis-progress");
const log = document.getElementById("analysis-log");
>>>>>>> rishabh/analysis

let requestRunning = false;

function setRunning(running) {
  requestRunning = running;
  analyseButton.disabled = running;
  resumeButton.disabled = running;
}

async function runAnalysis() {
  if (requestRunning) return;
  setRunning(true);
  resumeButton.hidden = true;

  try {
    while (true) {
<<<<<<< HEAD
      const response = await fetch('/api/analyze', {
        method: 'POST',
        headers: {Accept: 'application/json'},
=======
      const response = await fetch("/api/analyze", {
        method: "POST",
        headers: {"Accept": "application/json"},
>>>>>>> rishabh/analysis
      });
      const result = await response.json();

      if (!response.ok) {
<<<<<<< HEAD
        log.textContent = result.error || 'Analysis could not run.';
=======
        log.textContent = result.error || "Analysis could not run.";
>>>>>>> rishabh/analysis
        resumeButton.hidden = false;
        break;
      }

      const validRows = result.total_rows - result.blank_rows;
      progressBar.max = validRows;
      progressBar.value = result.analysed_rows;
<<<<<<< HEAD
      log.textContent = result.message ||
        `${result.processed_unique} unique comment(s) processed; ` +
        `${result.analysed_rows} analysed of ${validRows} valid rows.`;

      if (!result.has_more) break;
      if (result.processed_unique === 0) {
        resumeButton.hidden = false;
        break;
      }
    }
  } catch {
    log.textContent = 'Analysis could not run. Check your connection and resume.';
=======
      log.textContent =
        `${result.processed_unique} unique comment(s) processed; ` +
        `${result.analysed_rows} analysed of ${validRows} valid rows.`;

      if (result.message) {
        log.textContent = result.message;
      }

      if (!result.has_more) break;
    }
  } catch (_error) {
    log.textContent = "Analysis could not run. Please try again.";
>>>>>>> rishabh/analysis
    resumeButton.hidden = false;
  } finally {
    setRunning(false);
  }
}

<<<<<<< HEAD
analyseButton.addEventListener('click', runAnalysis);
resumeButton.addEventListener('click', runAnalysis);
=======
analyseButton.addEventListener("click", runAnalysis);
resumeButton.addEventListener("click", runAnalysis);
>>>>>>> rishabh/analysis
