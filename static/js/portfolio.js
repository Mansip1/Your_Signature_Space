let currentImages = [];
let currentIndex = 0;

function openModal(src) {
    const modal = document.getElementById("imgModal");
    const modalImg = document.getElementById("modalImg");

    // Get all visible images (filtered category)
    currentImages = Array.from(
        document.querySelectorAll(".gallery:not([style*='display: none']) img")
    );

    currentIndex = currentImages.findIndex(img => img.src === src);

    modal.style.display = "flex";
    modalImg.src = src;
}

function closeModal() {
    document.getElementById("imgModal").style.display = "none";
}

function changeSlide(step) {
    currentIndex += step;

    if (currentIndex < 0) currentIndex = currentImages.length - 1;
    if (currentIndex >= currentImages.length) currentIndex = 0;

    document.getElementById("modalImg").src = currentImages[currentIndex].src;
}
document.getElementById("imgModal").addEventListener("click", function (e) {
    if (e.target.id === "imgModal") {
        closeModal();
    }
});
document.addEventListener("keydown", function(e) {
    if (e.key === "Escape") closeModal();
});
