// How wide each painted letter is, in ems (read from public/fonts/pavement.woff2).
// Lets a word fill its lane exactly, in the HTML, before any script runs.
const EM: Record<string, number> = {" ": 0.254, "!": 0.307, "&": 0.72, "'": 0.254, "(": 0.38, ")": 0.38, "+": 0.633, ",": 0.256, "-": 0.419, ".": 0.248, "/": 0.531, "0": 0.662, "1": 0.407, "2": 0.611, "3": 0.599, "4": 0.648, "5": 0.608, "6": 0.619, "7": 0.54, "8": 0.634, "9": 0.619, ":": 0.248, "?": 0.509, "A": 0.727, "B": 0.7, "C": 0.636, "D": 0.718, "E": 0.631, "F": 0.578, "G": 0.679, "H": 0.727, "I": 0.299, "J": 0.56, "K": 0.721, "L": 0.568, "M": 0.811, "N": 0.721, "O": 0.72, "P": 0.64, "Q": 0.721, "R": 0.696, "S": 0.617, "T": 0.608, "U": 0.718, "V": 0.69, "W": 0.85, "X": 0.698, "Y": 0.695, "Z": 0.636, "’": 0.256};

/** Width of a line of painted capitals, in ems (0.01em of tracking included). */
export const ems = (line: string) =>
  Number([...line.toUpperCase()].reduce((n, ch) => n + (EM[ch] ?? 0.6) + 0.01, 0).toFixed(3));
