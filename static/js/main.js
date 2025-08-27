function predictStudent(studentId) {
  fetch(`/students/${studentId}/predict`, { method: 'POST' })
    .then(r => r.json())
    .then(data => {
      if (data && data.prediction) {
        const cell = document.querySelector(`#pred-${studentId}`);
        if (cell) cell.textContent = data.prediction;
      }
    })
    .catch(console.error);
}
