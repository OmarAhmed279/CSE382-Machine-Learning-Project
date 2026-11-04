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

buttons.forEach((button) => {
  button.addEventListener("click", () => {
    const target = button.dataset.view;

    buttons.forEach((item) => item.classList.toggle("active", item === button));
    views.forEach((view) => view.classList.toggle("active", view.id === target));

    window.scrollTo({ top: 0, behavior: "smooth" });
  });
});
