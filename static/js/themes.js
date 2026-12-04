/* Draw the theme distribution from the counts rendered by the Themes route. */
(function () {
  "use strict";

  var chart;
  var chartDataElement = document.getElementById("theme-chart-data");
  var canvas = document.getElementById("theme-chart");
  var emptyMessage = document.getElementById("theme-chart-empty");
  var errorMessage = document.getElementById("theme-chart-error");

  if (!chartDataElement || !canvas) {
    return;
  }

  function showError(message) {
    canvas.hidden = true;
    emptyMessage.hidden = true;
    errorMessage.textContent = message;
    errorMessage.hidden = false;
  }

  function drawChart(themeCounts) {
    var labels = themeCounts.map(function (item) { return item.label; });
    var values = themeCounts.map(function (item) { return item.total; });
    var hasComments = values.some(function (value) { return value > 0; });

    if (!hasComments) {
      canvas.hidden = true;
      emptyMessage.hidden = false;
      return;
    }

    if (typeof window.Chart !== "function") {
      var chartScript = document.createElement("script");
      chartScript.src = "https://cdn.jsdelivr.net/npm/chart.js@4.4.8/dist/chart.umd.min.js";
      chartScript.onload = function () {
        if (typeof window.Chart !== "function") {
          showError("The chart library loaded, but the theme chart could not be started.");
          return;
        }
        createChart(labels, values);
      };
      chartScript.onerror = function () {
        showError("The theme chart could not load. Check your connection and refresh the page.");
      };
      document.head.appendChild(chartScript);
      return;
    }

    createChart(labels, values);
  }

  function createChart(labels, values) {
    try {
      if (chart) {
        chart.destroy();
      }
      canvas.hidden = false;
      emptyMessage.hidden = true;
      errorMessage.hidden = true;
      chart = new window.Chart(canvas.getContext("2d"), {
        type: "bar",
        data: {
          labels: labels,
          datasets: [{
            label: "Analysed comments",
            data: values,
            backgroundColor: "#4b83e6",
            borderRadius: 5
          }]
        },
        options: {
          indexAxis: "y",
          responsive: true,
          maintainAspectRatio: false,
          scales: {
            x: {
              beginAtZero: true,
              ticks: { precision: 0 }
            }
          },
          plugins: {
            legend: { display: false }
          }
        }
      });
    } catch (error) {
      showError("The theme chart could not be displayed. Refresh the page to try again.");
    }
  }

  try {
    drawChart(JSON.parse(chartDataElement.textContent));
  } catch (error) {
    showError("Theme chart data could not be read. Refresh the page to try again.");
  }
}());
