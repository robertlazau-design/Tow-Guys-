// How wide each painted letter is, in capital heights (made by tools/road/fonts.py).
// Lets a line fill its lane exactly, in the HTML, before any script runs.
const EM: Record<string, number> = {" ": 0.2, "!": 0.332, "&": 0.584, "'": 0.321, "(": 0.435, ")": 0.435, "+": 0.695, ",": 0.334, "-": 0.357, ".": 0.334, "/": 0.659, "0": 0.505, "1": 0.389, "2": 0.518, "3": 0.503, "4": 0.531, "5": 0.509, "6": 0.51, "7": 0.455, "8": 0.5, "9": 0.508, ":": 0.334, "?": 0.54, "A": 0.532, "B": 0.522, "C": 0.514, "D": 0.523, "E": 0.428, "F": 0.426, "G": 0.514, "H": 0.526, "I": 0.276, "J": 0.346, "K": 0.571, "L": 0.394, "M": 0.7, "N": 0.519, "O": 0.517, "P": 0.518, "Q": 0.527, "R": 0.552, "S": 0.527, "T": 0.45, "U": 0.523, "V": 0.545, "W": 0.825, "X": 0.526, "Y": 0.51, "Z": 0.403, "’": 0.291};

export const ems = (line: string) =>
  Number([...line.toUpperCase()].reduce((n, ch) => n + (EM[ch] ?? 0.45), 0).toFixed(3));
