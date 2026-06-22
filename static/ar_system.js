// Welcome Screen Dismissal System
const welcomeModal = document.querySelector('#welcome-modal');
const startBtn = document.querySelector('#start-btn');

if (startBtn && welcomeModal) {
    startBtn.addEventListener('click', () => {
        welcomeModal.style.opacity = '0';
        welcomeModal.style.visibility = 'hidden';
    });
}

const popup = document.querySelector('#popup-text'); // Uses JavaScript's "Search Engine" to look for an HTML tag with the ID "popup-text"
const title = document.querySelector('#popup-title');
const desc = document.querySelector('#popup-desc');
const popupImg = document.querySelector('#popup-img');
const popupCaption = document.querySelector('#popup-caption');
const scrollContainer = document.querySelector('#popup-scroll-container');

// "." tells the JavaScript engine to look for an element with the class "findable"
// "forEach" loops through each element with the class "findable"
// target => creates a temporary variable named "target" to represent the specific HTML block the loop is currently processing
document.querySelectorAll('.findable').forEach(target => { 
    
    // What happens when the camera finds the image
    // .addEventListener adds a "sensor" to the current target
    // "targetFound" is the signal that broadcasts when the camera finds the image
    
    target.addEventListener("targetFound", () => {
        console.log("targetFound:", target.dataset.title, "| img:", target.dataset.img);
        if (scrollContainer) scrollContainer.scrollTop = 0;

        // Reset image and caption so they don't bleed into the next target
        popupImg.src = "";
        popupImg.style.display = "none";
        popupCaption.style.display = "none";

        // Sets the title and description
        title.innerText = target.dataset.title;
        desc.innerText = target.dataset.desc;
        
        // Image Controller
        // If the target has an image path that's not empty, load it and show the image
        if (target.dataset.img && target.dataset.img !== "") {
            popupImg.src = target.dataset.img;
            popupImg.style.display = "block";
            
            // Caption Controller
            // If there's a caption, show it. Otherwise, hide it.
            if (target.dataset.caption && target.dataset.caption !== "") {
                popupCaption.innerText = target.dataset.caption;
                popupCaption.style.display = "block";
            } else {
                popupCaption.style.display = "none";
            }
        // If there's no image, hide both the image and caption.
        } else {
            popupImg.src = "";
            popupImg.style.display = "none";
            popupCaption.style.display = "none";
        }
        
        popup.classList.remove("hide");
        popup.classList.add("show");
    });
    
    target.addEventListener("targetLost", () => {
        popup.classList.remove("show");
        popup.classList.add("hide");
    });
});