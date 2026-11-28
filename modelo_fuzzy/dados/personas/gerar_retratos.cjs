// Gera os retratos das personas (dados/personas/<id>.svg) com a biblioteca DiceBear.
// Estilo: Avataaars, de Pablo Stanley (avataaars.com), livre para uso pessoal e comercial.
// Os retratos já estão no repositório; só rode de novo se mudar uma persona.
//
// Uso (Node 18+), numa pasta fora do repositório:
//   npm install @dicebear/core@9.2.2 @dicebear/collection@9.2.2
//   NODE_PATH=<essa pasta>/node_modules node modelo_fuzzy/dados/personas/gerar_retratos.cjs
const fs = require("fs");
const path = require("path");
const { createAvatar } = require("@dicebear/core");
const { avataaars } = require("@dicebear/collection");

// Cada traço é fixado à mão (nada sorteado), para o retrato combinar com a persona.
const base = { style: ["circle"], nose: ["default"], accessoriesProbability: 0, facialHairProbability: 0 };
const RETRATOS = {
  helena: { backgroundColor: ["b6e3f4"], skinColor: ["d08b5b"], top: ["curvy"], hairColor: ["4a312c"],
    clothing: ["shirtScoopNeck"], clothesColor: ["65c9ff"], eyes: ["happy"], eyebrows: ["defaultNatural"], mouth: ["smile"] },
  rafael: { backgroundColor: ["d1d4f9"], skinColor: ["edb98a"], top: ["shortFlat"], hairColor: ["2c1b18"],
    facialHair: ["beardLight"], facialHairColor: ["2c1b18"], facialHairProbability: 100,
    accessories: ["prescription02"], accessoriesColor: ["262e33"], accessoriesProbability: 100,
    clothing: ["collarAndSweater"], clothesColor: ["25557c"], eyes: ["default"], eyebrows: ["defaultNatural"], mouth: ["smile"] },
  kaua: { backgroundColor: ["ffdfbf"], skinColor: ["ae5d29"], top: ["shortCurly"], hairColor: ["2c1b18"],
    clothing: ["hoodie"], clothesColor: ["ff5c5c"], eyes: ["wink"], eyebrows: ["raisedExcitedNatural"], mouth: ["twinkle"] },
  beatriz: { backgroundColor: ["c0aede"], skinColor: ["ffdbb4"], top: ["bob"], hairColor: ["2c1b18"],
    accessories: ["round"], accessoriesColor: ["262e33"], accessoriesProbability: 100,
    clothing: ["blazerAndShirt"], clothesColor: ["262e33"], eyes: ["default"], eyebrows: ["defaultNatural"], mouth: ["default"] },
  cida: { backgroundColor: ["ffd5dc"], skinColor: ["614335"], top: ["bun"], hairColor: ["e8e1e1"],
    accessories: ["prescription01"], accessoriesColor: ["929598"], accessoriesProbability: 100,
    clothing: ["collarAndSweater"], clothesColor: ["ffafb9"], eyes: ["happy"], eyebrows: ["defaultNatural"], mouth: ["smile"] },
  thiago: { backgroundColor: ["c1e8c8"], skinColor: ["ffdbb4"], top: ["shaggy"], hairColor: ["b58143"],
    facialHair: ["beardMedium"], facialHairColor: ["b58143"], facialHairProbability: 100,
    clothing: ["graphicShirt"], clothingGraphic: ["deer"], clothesColor: ["a7ffc4"],
    eyes: ["default"], eyebrows: ["defaultNatural"], mouth: ["default"] },
  juliana: { backgroundColor: ["ffeaa7"], skinColor: ["ae5d29"], top: ["straight01"], hairColor: ["2c1b18"],
    clothing: ["shirtVNeck"], clothesColor: ["ff488e"], eyes: ["happy"], eyebrows: ["defaultNatural"], mouth: ["smile"] },
  paulo: { backgroundColor: ["dfe6e9"], skinColor: ["d08b5b"], top: ["sides"], hairColor: ["e8e1e1"],
    facialHair: ["beardLight"], facialHairColor: ["e8e1e1"], facialHairProbability: 100,
    accessories: ["prescription02"], accessoriesColor: ["3c4f5c"], accessoriesProbability: 100,
    clothing: ["blazerAndSweater"], clothesColor: ["3c4f5c"], eyes: ["default"], eyebrows: ["defaultNatural"], mouth: ["default"] },
};

for (const [id, traços] of Object.entries(RETRATOS)) {
  const svg = createAvatar(avataaars, { seed: id, ...base, ...traços }).toString();
  fs.writeFileSync(path.join(__dirname, `${id}.svg`), svg + "\n");
  console.log(`${id}.svg`);
}
