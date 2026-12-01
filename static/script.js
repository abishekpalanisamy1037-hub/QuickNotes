
// ===================================
// QUICKNOTE - JAVASCRIPT
// ===================================

// Get HTML elements
const newNoteBtn = document.getElementById("newNoteBtn");
const noteModal = document.getElementById("noteModal");
const closeModal = document.getElementById("closeModal");
const cancelNote = document.getElementById("cancelNote");

const noteTitle = document.getElementById("noteTitle");
const noteContent = document.getElementById("noteContent");
const saveNoteBtn = document.getElementById("saveNote");

const notesContainer = document.getElementById("notesContainer");
const noteCount = document.getElementById("noteCount");
const searchInput = document.getElementById("searchInput");

let allNotes = [];
let editingNoteId = null;


// ===================================
// OPEN AND CLOSE MODAL
// ===================================

function openModal() {
    noteModal.style.display = "flex";
    noteTitle.focus();
}

function closeNoteModal() {
    noteModal.style.display = "none";

    noteTitle.value = "";
    noteContent.value = "";

    editingNoteId = null;
    saveNoteBtn.textContent = "Save Note";
}

function createNewNote() {
    editingNoteId = null;

    noteTitle.value = "";
    noteContent.value = "";

    saveNoteBtn.textContent = "Save Note";

    openModal();
}


// Button events
newNoteBtn.addEventListener("click", createNewNote);
closeModal.addEventListener("click", closeNoteModal);
cancelNote.addEventListener("click", closeNoteModal);


// ===================================
// SAVE OR UPDATE NOTE
// ===================================

saveNoteBtn.onclick = async function () {

    const title = noteTitle.value.trim();
    const content = noteContent.value.trim();

    if (!title || !content) {
        alert("Please enter both title and content!");
        return;
    }

    saveNoteBtn.disabled = true;

    try {

        const isEditing = editingNoteId !== null;

        const url = isEditing
            ? `/api/notes/${editingNoteId}`
            : "/api/notes";

        const response = await fetch(url, {
            method: isEditing ? "PUT" : "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                title: title,
                content: content
            })
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.error || "Something went wrong");
        }

        alert(isEditing
            ? "Note updated successfully!"
            : "Note saved successfully!"
        );

        closeNoteModal();

        await loadNotes();

    } catch (error) {

        alert("Error: " + error.message);

    } finally {

        saveNoteBtn.disabled = false;

    }
};


// ===================================
// DISPLAY NOTES
// ===================================

function displayNotes(notes) {

    notesContainer.replaceChildren();

    noteCount.textContent = `${notes.length} Notes`;

    if (notes.length === 0) {

        const empty = document.createElement("div");
        empty.className = "empty-state";

        const icon = document.createElement("div");
        icon.className = "empty-icon";
        icon.textContent = "📝";

        const heading = document.createElement("h3");
        heading.textContent = "No notes yet";

        const message = document.createElement("p");
        message.textContent =
            "Your thoughts deserve a place. Create your first note!";

        empty.append(icon, heading, message);
        notesContainer.appendChild(empty);

        return;
    }

    notes.forEach(note => {

        const card = document.createElement("div");
        card.className = "note-card";

        const heading = document.createElement("h3");
        heading.textContent = note.title;

        const content = document.createElement("p");
        content.className = "note-card-content";
        content.textContent = note.content;

        const date = document.createElement("small");
        date.textContent = "Created: " + note.created_at;

        // Edit button
        const editBtn = document.createElement("button");
        editBtn.textContent = "✏️ Edit";
        editBtn.className = "edit-btn";

        editBtn.addEventListener("click", function () {

            editingNoteId = note.id;

            noteTitle.value = note.title;
            noteContent.value = note.content;

            saveNoteBtn.textContent = "Update Note";

            openModal();

        });

       
// Delete button
const deleteBtn = document.createElement("button");
deleteBtn.textContent = "🗑️ Delete";
deleteBtn.className = "delete-btn";

deleteBtn.addEventListener("click", async function () {

    const confirmDelete = confirm(
        "Are you sure you want to delete this note?"
    );

    if (!confirmDelete) return;

    try {
        const response = await fetch(`/api/notes/${note.id}`, {
            method: "DELETE"
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.error || "Delete failed");
        }

        alert("Note deleted successfully!");

        await loadNotes();

    } catch (error) {
        alert("Error: " + error.message);
    }
});

card.append(heading, content, date, editBtn, deleteBtn);

notesContainer.appendChild(card);


    });
}


// ===================================
// LOAD NOTES FROM DATABASE
// ===================================

async function loadNotes() {

    try {

        const response = await fetch("/api/notes");

        if (!response.ok) {
            throw new Error("Could not load notes");
        }

        allNotes = await response.json();

        displayNotes(allNotes);

    } catch (error) {

        console.error("Loading error:", error);

    }
}


// ===================================
// SEARCH NOTES
// ===================================

searchInput.addEventListener("input", function () {

    const searchText = searchInput.value.toLowerCase();

    const filteredNotes = allNotes.filter(note =>
        note.title.toLowerCase().includes(searchText) ||
        note.content.toLowerCase().includes(searchText)
    );

    displayNotes(filteredNotes);

});


// ===================================
// INITIALIZE APPLICATION
// ===================================

loadNotes();
