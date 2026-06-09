
// Gets the HTML elements and save as variables so I can control them with JavaScript
const popup = document.querySelector('#popup-text');

// Creates a function that accepts variables
function setupTargetTracker(targetElement, displayText) {
    
    targetElement.addEventListener("targetFound", () => {
        popup.innerText = displayText;
        popup.classList.add("show");
    });
    
    targetElement.addEventListener("targetLost", () => {
        popup.classList.remove("show");
    });
}
 // Gets the specific AR element from the HTML
const actSubsetTarget = document.querySelector('#act-subset');

// Calls the function and passes in the AR element and the text to display
setupTargetTracker(actSubsetTarget, "ACT Subset Found!");
