function showLove() {
  document.getElementById("message").innerHTML =
    "তুমি আমার জীবনের একটি সুন্দর অনুভূতি। ❤️<br>তোমার হাসি সবসময় এমনই থাকুক। 🌹<br>অনেক অনেক ভালোবাসি তোমাকে! 💗";
}

const hearts = document.getElementById("hearts");

function createHeart() {
  const heart = document.createElement("div");
  heart.className = "heart";
  heart.textContent = ["❤️","💗","💕","💖","🌸"][Math.floor(Math.random()*5)];
  heart.style.left = Math.random()*100 + "vw";
  heart.style.fontSize = (18+Math.random()*25) + "px";
  heart.style.animationDuration = (5+Math.random()*5) + "s";
  hearts.appendChild(heart);
  setTimeout(() => heart.remove(), 10000);
}
setInterval(createHeart, 600);

const photoInput = document.getElementById("photos");
const preview = document.getElementById("preview");
const sendButton = document.getElementById("sendPhotos");
const statusBox = document.getElementById("uploadStatus");

photoInput.addEventListener("change", function() {
  preview.innerHTML = "";
  const files = Array.from(this.files);

  if (files.length > 20) {
    statusBox.textContent = "একবারে সর্বোচ্চ ২০টি ছবি নির্বাচন করো ❤️";
    this.value = "";
    return;
  }

  files.forEach(file => {
    if (!file.type.startsWith("image/")) return;
    if (file.size > 8 * 1024 * 1024) {
      statusBox.textContent = file.name + " ছবিটি ৮ MB-এর বেশি।";
      return;
    }
    const image = document.createElement("img");
    image.src = URL.createObjectURL(file);
    image.style.width = "100px";
    image.style.margin = "5px";
    image.style.borderRadius = "12px";
    preview.appendChild(image);
  });

  statusBox.textContent = files.length + "টি ছবি নির্বাচিত ❤️";
});

sendButton.addEventListener("click", async function() {
  const files = Array.from(photoInput.files);

  if (!files.length) {
    statusBox.textContent = "আগে ছবি নির্বাচন করো ❤️";
    return;
  }
  if (files.length > 20 || files.some(f => !f.type.startsWith("image/") || f.size > 8*1024*1024)) {
    statusBox.textContent = "সর্বোচ্চ ২০টি ছবি; প্রতিটি ৮ MB-এর মধ্যে হতে হবে।";
    return;
  }

  const data = new FormData();
  files.forEach(file => data.append("photos", file));

  sendButton.disabled = true;
  sendButton.textContent = "পাঠানো হচ্ছে...";

  try {
    const response = await fetch("/api/upload", {
      method: "POST",
      body: data
    });
    const result = await response.json();
    if (!response.ok) throw new Error(result.error || "ছবি পাঠানো যায়নি");

    statusBox.textContent = result.message + " (" + result.count + "টি ছবি)";
    photoInput.value = "";
    preview.innerHTML = "";
  } catch (error) {
    statusBox.textContent = "সমস্যা: " + error.message;
  } finally {
    sendButton.disabled = false;
    sendButton.textContent = "SEND ❤️";
  }
});
