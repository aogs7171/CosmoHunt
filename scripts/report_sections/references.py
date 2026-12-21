"""References: Authentic IEEE-formatted citations."""

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt
from .styles_and_xml import PageTracker, add_chapter_title, set_run_font

IEEE_REFERENCES = [
    "[1] W. J. Borucki et al., \"Kepler planet-detection mission: Introduction and first results,\" Science, vol. 327, no. 5968, pp. 977–980, Feb. 2010.",
    "[2] G. R. Ricker et al., \"Transiting Exoplanet Survey Satellite (TESS),\" Journal of Astronomical Telescopes, Instruments, and Systems, vol. 1, no. 1, Art. no. 014003, Jan. 2015.",
    "[3] S. Giacalone et al., \"Vetting of 384 TESS Objects of Interest with TRICERATOPS and statistical validation of 12 planet candidates,\" The Astronomical Journal, vol. 161, no. 1, Art. no. 24, Jan. 2021.",
    "[4] Gaia Collaboration et al., \"Gaia Data Release 3: Summary of the content and survey properties,\" Astronomy & Astrophysics, vol. 674, Art. no. A1, Jun. 2023.",
    "[5] G. Kovacs, S. Zucker, and T. Mazeh, \"A box-fitting algorithm in the search for periodic transits,\" Astronomy & Astrophysics, vol. 391, no. 1, pp. 369–377, Aug. 2002.",
    "[6] M. Hippke and R. Heller, \"Optimized transit detection algorithm to search for periodic transits of small planets,\" Astronomy & Astrophysics, vol. 623, Art. no. A39, Mar. 2019.",
    "[7] L. Kreidberg, \"batman: BAsic Transit Model cAlculatioN in Python,\" Publications of the Astronomical Society of the Pacific, vol. 127, no. 957, pp. 1161–1165, Nov. 2015.",
    "[8] D. Foreman-Mackey, D. W. Hogg, D. Lang, and J. Goodman, \"emcee: The MCMC hammer,\" Publications of the Astronomical Society of the Pacific, vol. 125, no. 925, pp. 306–312, Mar. 2013.",
    "[9] F. T. Liu, K. M. Ting, and Z.-H. Zhou, \"Isolation forest,\" in Proc. 8th IEEE International Conference on Data Mining (ICDM), Pisa, Italy, Dec. 2008, pp. 413–422.",
    "[10] B. Paczynski, \"Gravitational microlensing by the galactic halo,\" The Astrophysical Journal, vol. 304, pp. 1–5, May 1986.",
    "[11] K. C. Sahu et al., \"An isolated stellar-mass black hole detected through astrometric microlensing,\" The Astrophysical Journal, vol. 933, no. 1, Art. no. 83, Jul. 2022.",
    "[12] M. J. Holman et al., \"Kepler-9: A system of multiple planets transiting a sun-like star, confirmed by timing variations,\" Science, vol. 330, no. 6000, pp. 51–54, Oct. 2010.",
    "[13] H. Rein and S.-F. Liu, \"REBOUND: An open-source multi-purpose N-body code for collisional dynamics,\" Astronomy & Astrophysics, vol. 537, Art. no. A128, Jan. 2012.",
    "[14] H. Rein and D. S. Spiegel, \"IAS15: A fast, adaptive, high-order integrator for gravitational dynamics, accurate to machine precision over a billion orbits,\" Monthly Notices of the Royal Astronomical Society, vol. 446, no. 2, pp. 1424–1437, Jan. 2015.",
    "[15] P. M. Cincotta and C. Simo, \"Simple tools to study global dynamics in non-axisymmetric galactic potentials – I,\" Astronomy and Astrophysics Supplement Series, vol. 147, no. 2, pp. 205–228, Dec. 2000.",
    "[16] L. Huang et al., \"A survey on hallucination in large language models: Principles, taxonomy, challenges, and open questions,\" ACM Transactions on Information Systems, vol. 43, no. 2, pp. 1–55, 2025.",
    "[17] P. Lewis et al., \"Retrieval-augmented generation for knowledge-intensive NLP tasks,\" in Advances in Neural Information Processing Systems (NeurIPS), vol. 33, pp. 9459–9474, 2020.",
    "[18] K. E. Conroy et al., \"Physics of eclipsing binaries. V. General framework for solving the inverse problem,\" The Astrophysical Journal Supplement Series, vol. 250, no. 2, Art. no. 34, Oct. 2020.",
    "[19] F. Forster et al., \"The Automatic Learning for the Rapid Classification of Events (ALeRCE) alert broker,\" The Astronomical Journal, vol. 161, no. 5, Art. no. 242, May 2021.",
    "[20] R. L. Akeson et al., \"The NASA Exoplanet Archive: Data and tools for exoplanet research,\" Publications of the Astronomical Society of the Pacific, vol. 125, no. 930, pp. 989–999, Aug. 2013.",
    "[21] Astropy Collaboration et al., \"The Astropy Project: Sustaining and growing a community-oriented open-source project and the latest major release (v5.0) of the core package,\" The Astrophysical Journal, vol. 935, no. 2, Art. no. 167, Aug. 2022.",
    "[22] A. Savitzky and M. J. E. Golay, \"Smoothing and differentiation of data by simplified least squares procedures,\" Analytical Chemistry, vol. 36, no. 8, pp. 1627–1639, Jul. 1964.",
    "[23] P. Virtanen et al., \"SciPy 1.0: Fundamental algorithms for scientific computing in Python,\" Nature Methods, vol. 17, pp. 261–272, Feb. 2020.",
    "[24] C. R. Harris et al., \"Array programming with NumPy,\" Nature, vol. 585, pp. 357–362, Sep. 2020.",
    "[25] F. Pedregosa et al., \"Scikit-learn: Machine learning in Python,\" Journal of Machine Learning Research, vol. 12, pp. 2825–2830, Oct. 2011.",
    "[26] S. Ramirez, \"FastAPI: Modern, fast (high-performance) web framework for building APIs with Python 3.8+,\" 2018. [Online]. Available: https://fastapi.tiangolo.com/",
    "[27] Meta Open Source, \"React: The library for web and native user interfaces,\" 2024. [Online]. Available: https://react.dev/",
    "[28] R. Cabello (mrdoob) et al., \"Three.js: JavaScript 3D WebGL library,\" 2024. [Online]. Available: https://threejs.org/",
    "[29] Plotly Technologies Inc., \"Collaborative data science: Plotly.js graphing library,\" Montreal, QC, 2024. [Online]. Available: https://plotly.com/javascript/",
    "[30] Google AI for Developers, \"Gemini API and google-genai Python SDK documentation,\" 2025. [Online]. Available: https://ai.google.dev/gemini-api/docs",
]


def build_references(doc: Document, tracker: PageTracker) -> None:
    add_chapter_title(doc, tracker, "REFERENCES", page_break=True, toc_label="REFERENCES")
    for ref in IEEE_REFERENCES:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.left_indent = Inches(0.40)
        p.paragraph_format.first_line_indent = Inches(-0.40)
        p.paragraph_format.line_spacing = 1.4
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(5)
        r = p.add_run(ref)
        set_run_font(r, "Times New Roman", 11.5, bold=False)
        tracker.advance(tracker.estimate_text_height(ref, 11.5, 1.4, 74, 0.0, 5.0))
