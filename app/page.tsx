const jogos = [
  { nome: "Truco", detalhe: "Paulista, mineiro e mais", disponivel: true },
  { nome: "Buraco", detalhe: "Canastras e batidas", disponivel: false },
  { nome: "UNO", detalhe: "Pontos das cartas", disponivel: false },
  { nome: "Placar livre", detalhe: "Você cria as regras", disponivel: false },
];

export default function Home() {
  return (
    <main className="flex flex-1 flex-col items-center gap-10 px-6 py-10">
      {/* Espaço reservado para as manilhas em 3D */}
      <div className="flex flex-1 flex-col items-center justify-center text-center">
        <h1 className="text-4xl font-bold text-ouro font-display">Tento</h1>
      </div>

      <div className="grid grid-cols-2 gap-3 w-full max-w-sm">
        {jogos.map((jogo) => (
          <div
            key={jogo.nome}
            className="flex flex-col gap-1 rounded-2xl border border-linha bg-feltro p-4"
          >
            <span className="font-display text-xl">{jogo.nome}</span>
            <span className="text-sm text-apagado">{jogo.detalhe}</span>
            <span
              className={`text-xs font-bold ${jogo.disponivel ? "text-ouro" : "text-apagado"}`}
            >
              {jogo.disponivel ? "Disponível" : "Em breve"}
            </span>
          </div>
        ))}
      </div>
    </main>
  );
}
