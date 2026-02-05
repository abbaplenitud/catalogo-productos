const WHATSAPP_NUMBER = "59895668742"; // poné tu número real sin + ni espacios

export const getWhatsAppLink = (productName) => {
  const message = `Hola, quiero comprar el producto: ${productName}`;
  return `https://wa.me/${WHATSAPP_NUMBER}?text=${encodeURIComponent(message)}`;
};
