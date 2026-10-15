"""Small constructors for thesis content blocks.

Inline markup inside text: **bold**, *italic*, `code`, and citations [@key] or [@a; @b].
build_thesis.py turns the blocks into Word XML using the department template's styles.
"""


def H1(text):            # chapter (style "Chapters" = Heading 1, numbered automatically)
    return ("h1", text)


def H2(text):            # section (Heading 2)
    return ("h2", text)


def H3(text):            # sub-section (Heading 3)
    return ("h3", text)


def H4(text):            # sub-subsection (Heading 4)
    return ("h4", text)


def P(text):             # body paragraph
    return ("p", text)


def B(items):            # bulleted list
    return ("bullets", items)


def T(caption, header, rows, widths=None, note=None, label=None, font=None):
    """Table with a caption above it (Table X.Y, numbered automatically)."""
    return ("table", {"caption": caption, "header": header, "rows": rows,
                      "widths": widths, "note": note, "label": label, "font": font})


def F(path, caption, width_cm=15.0, label=None):
    """Figure with a caption below it (Figure X.Y, numbered automatically)."""
    return ("figure", {"path": path, "caption": caption, "width_cm": width_cm, "label": label})


def CODE(text):          # code listing, monospace, single spacing
    return ("code", text)


def EQ(text):            # centred equation line
    return ("eq", text)


def AH(text):            # appendix heading (style Appendix_Head, "APPENDIX A:" added automatically)
    return ("appendix", text)


def CODEFILE(path):      # code listing read from a project file at build time
    return ("codefile", path)


def CSVTABLE(caption, path, columns, headers, widths, label, number_format=None, value_map=None):
    """Table read from a CSV file at build time (used for the full results in the appendix)."""
    return ("csvtable", {"caption": caption, "path": path, "columns": columns, "headers": headers,
                         "widths": widths, "label": label, "number_format": number_format or {},
                         "value_map": value_map or {}})
