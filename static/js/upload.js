const analyseButton = document.querySelector('#analyse-button');
const resumeButton = document.querySelector('#resume-button');
const progressBar = document.querySelector('#analysis-progress');
const log = document.querySelector('#analysis-log');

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
      const response = await fetch('/api/analyze', {
        method: 'POST',
        headers: {Accept: 'application/json'},
      });
      const result = await response.json();

      if (!response.ok) {
        log.textContent = result.error || 'Analysis could not run.';
        resumeButton.hidden = false;
        break;
      }

      const validRows = result.total_rows - result.blank_rows;
      progressBar.max = validRows;
      progressBar.value = result.analysed_rows;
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
    resumeButton.hidden = false;
  } finally {
    setRunning(false);
  }
}

analyseButton.addEventListener('click', runAnalysis);
resumeButton.addEventListener('click', runAnalysis);
