(function () {
  const stream = document.getElementById("event-stream");
  if (!stream) {
    return;
  }

  function protocol() {
    return window.location.protocol === "https:" ? "wss" : "ws";
  }

  function row(event) {
    const item = document.createElement("li");
    item.dataset.eventId = String(event.id);
    const stamp = (event.occurred_at || "").replace("T", " ");
    const clock = stamp.length >= 19 ? stamp.slice(11, 19) : stamp.slice(0, 8);
    item.innerHTML =
      "<time>" +
      clock +
      "</time><code>" +
      event.event_type +
      "</code><span>" +
      event.source +
      "</span><span class=\"result\">" +
      event.result +
      "</span>";
    return item;
  }

  function connect() {
    const socket = new WebSocket(protocol() + "://" + window.location.host + "/ws/events");
    socket.addEventListener("message", function (message) {
      const event = JSON.parse(message.data);
      const empty = stream.querySelector(".empty-row");
      if (empty) {
        empty.remove();
      }
      if (stream.querySelector('[data-event-id="' + event.id + '"]')) {
        return;
      }
      stream.insertBefore(row(event), stream.firstChild);
    });
    socket.addEventListener("close", function () {
      window.setTimeout(connect, 1500);
    });
  }

  connect();
})();
