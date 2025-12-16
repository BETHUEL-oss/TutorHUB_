// Example for progress chart
document.addEventListener('DOMContentLoaded', () => {
  const ctx = document.getElementById('progressChart');
  if (ctx) {
    new Chart(ctx, {
      type: 'line',
      data: {
        labels: ['Day 1', 'Day 2', 'Day 3'],  // Dynamic via template
        datasets: [{
          label: 'Progress %',
          data: [20, 50, 80],  // From context
          borderColor: '#B2D8B2',
        }]
      },
      options: { responsive: true }
    });
  }
});