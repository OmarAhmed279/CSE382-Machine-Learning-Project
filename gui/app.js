/*
      .-"""-.
     /  o o  \
    |    ^    |
     \  '-'  /
      '-----'
    made by sai :)
*/

const buttons = document.querySelectorAll(".nav-button");
const views = document.querySelectorAll(".view");

function showView(target) {
  buttons.forEach((item) => item.classList.toggle("active", item.dataset.view === target));
  views.forEach((view) => view.classList.toggle("active", view.id === target));
  window.scrollTo({ top: 0, behavior: "smooth" });
}

buttons.forEach((button) => {
  button.addEventListener("click", () => showView(button.dataset.view));
});

document.querySelectorAll("[data-view-link]").forEach((link) => {
  link.addEventListener("click", (event) => {
    event.preventDefault();
    showView(link.dataset.viewLink);
  });
});

document.addEventListener("keydown", (event) => {
  if (event.ctrlKey && event.shiftKey && event.key.toLowerCase() === "m") {
    event.preventDefault();
    showView("overview");
  }
});
