const form = document.getElementById("form");
 
form.addEventListener("submit", async (e) => {
  e.preventDefault();
 
  const data = new FormData(form);
 
  const res = await fetch("http://localhost:8000/generate", {
    method: "POST",
    body: data
  });
 
  const blob = await res.blob();
  const url = window.URL.createObjectURL(blob);
 
  const a = document.createElement("a");
  a.href = url;
  a.download = "passport_photo.pdf";
  a.click();
});

