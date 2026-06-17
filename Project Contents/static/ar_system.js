const popup = document.querySelector('#popup-text'); // Uses JavaScript's "Search Engine" to look for an HTML tag with the ID "popup-text"
const title = document.querySelector('#popup-title');
const desc = document.querySelector('#popup-desc');

// "." tells the JavaScript engine to look for an element with the class "findable"
// "forEach" loops through each element with the class "findable"
// target => creates a temporary variable named "target" to represent the specific HTML block the loop is currently processing
document.querySelectorAll('.findable').forEach(target => { 
    
    // What happens when the camera finds the image
    // .addEventListener adds a "sensor" to the current target
    // "targetFound" is the signal that broadcasts when the camera finds the image
    // "async" tells the browser to pause in the background so it doesn't freeze the camera feed
    target.addEventListener("targetFound", async () => {
        
        // Inject the text and show the box
        title.innerText = target.dataset.title;
        desc.innerText = target.dataset.desc;
        popup.classList.add("show");
    });
    
    // 2. What happens when the camera loses the image
    target.addEventListener("targetLost", () => {
        popup.classList.remove("show");
    });
});