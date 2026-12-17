const AUTOFILL_VALUES = {
  motor_flow: 273,
  motor_qty: 1,
  diesel_flow: 273,
  diesel_qty: 1,
  jockey_flow: 10.8,
  jockey_qty: 1,
  suction_vel: 2,
  delivery_vel: 2.5,
  hydrant_vel: 4.6,
};

document.addEventListener("DOMContentLoaded", () => {
  const autoFillBtn = document.getElementById("autofill-btn");
  const resetBtn = document.getElementById("reset-btn");
  const form = document.getElementById("pipe-form");

  if (autoFillBtn) {
    autoFillBtn.addEventListener("click", () => {
      Object.entries(AUTOFILL_VALUES).forEach(([fieldName, value]) => {
        const input = document.querySelector(`[name="${fieldName}"]`);
        if (input) {
          input.value = value;
        }
      });
    });
  }

  if (resetBtn && form) {
    resetBtn.addEventListener("click", () => {
      form.querySelectorAll('input[type="number"]').forEach((input) => {
        input.value = "";
      });
      const totalBox = document.getElementById("total-flow-box");
      if (totalBox) {
        totalBox.value = "";
      }
    });
  }
});