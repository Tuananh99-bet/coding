function changePeriod() {
  const input = document.getElementById('periodInput');
  const yearly = document.getElementById('periodType').value === 'year';
  input.type = yearly ? 'number' : 'month';
  input.value = '';
  input.placeholder = yearly ? 'Ví dụ: 2026' : '';
  if (yearly) { input.min = '2000'; input.max = '2100'; }
  else { input.removeAttribute('min'); input.removeAttribute('max'); }
}

function savePeriod() {
  const value = document.getElementById('periodInput').value;
  const yearly = document.getElementById('periodType').value === 'year';
  if (yearly ? !/^\d{4}$/.test(value) : !/^\d{4}-(0[1-9]|1[0-2])$/.test(value)) {
    alert('Vui lòng chọn tháng hoặc năm hợp lệ.');
    return false;
  }
  document.getElementById('monthYear').value = value;
  return true;
}
