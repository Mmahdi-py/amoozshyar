document.addEventListener("DOMContentLoaded", function () {
    const loader = document.getElementById("loader");
    const container = document.querySelector(".container");

    setTimeout(() => {
        loader.style.display = "none"; // مخفی کردن لودینگ
        container.classList.remove("hidden"); // نمایش محتویات
    }, 3000); // زمان 3 ثانیه برای لودینگ
});