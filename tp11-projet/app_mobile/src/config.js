// Adresse et cle de l'API : le seul fichier qui change selon l'endroit ou tourne l'application.
//   navigateur du poste (npm run web) : http://localhost:8000
//   emulateur Android                 : http://10.0.2.2:8000
//   telephone sur le meme wifi        : http://IP_DU_POSTE:8000
export const API = {
  url: process.env.EXPO_PUBLIC_API_URL || 'http://localhost:8000',
  cle: process.env.EXPO_PUBLIC_API_KEY || 'REPLACE_WITH_API_KEY',
};
