// Small interactions for the Before I Turn 30 bucket list.
const editDialog = document.getElementById("editDialog");
const editForm = document.getElementById("editForm");

document.querySelectorAll(".edit-trigger").forEach((button) => {
  button.addEventListener("click", () => {
    const id = button.dataset.id;
    editForm.action = `/edit/${id}`;
    document.getElementById("editTitle").value = button.dataset.title;
    document.getElementById("editCategory").value = button.dataset.category;
    document.getElementById("editDescription").value = button.dataset.description;
    document.getElementById("editDate").value = button.dataset.date;
    document.getElementById("editImage").value = button.dataset.image;
    editDialog.showModal();
  });
});

document.getElementById("closeDialog").addEventListener("click", () => {
  editDialog.close();
});

// Give the add form a tiny bit of feedback before it submits.
const addForm = document.querySelector(".dream-form");
addForm.addEventListener("submit", (event) => {
  const title = addForm.querySelector('[name="title"]').value.trim();
  if (!title) {
    event.preventDefault();
    addForm.querySelector('[name="title"]').focus();
  }
});
