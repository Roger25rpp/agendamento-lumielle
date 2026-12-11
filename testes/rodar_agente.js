// Recebe as mensagens do agente (JSON na entrada) e devolve o que o logica.js lê em cada uma, e o kit escolhido.
const A = require("../app/logica.js");
let entrada = "";
process.stdin.on("data", (p) => (entrada += p));
process.stdin.on("end", () => {
  const c = JSON.parse(entrada);
  process.stdout.write(JSON.stringify(c.textos.map((t) => {
    const lido = A.lerMensagemAgente(t);
    return { lido, kits: ["Logzz", "Braip", null].map((p) => A.kitDoCheckout(lido, c.links, p)) };
  })));
});
