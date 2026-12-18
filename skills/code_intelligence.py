import ast


class CodeIntelligence:

    def analyze_python(self, source):
        if not isinstance(source, str):
            return {"valid": False, "error": "Invalid input"}

        try:
            tree = ast.parse(source)

            functions = []
            classes = []
            imports = []

            for node in ast.walk(tree):

                if isinstance(node, ast.FunctionDef):
                    functions.append(node.name)

                elif isinstance(node, ast.ClassDef):
                    classes.append(node.name)

                elif isinstance(node, ast.Import):
                    imports.extend(
                        item.name for item in node.names
                    )

                elif isinstance(node, ast.ImportFrom):
                    imports.append(node.module or "")

            return {
                "valid": True,
                "functions": functions,
                "classes": classes,
                "imports": imports,
                "lines": len(source.splitlines())
            }

        except SyntaxError as error:
            return {
                "valid": False,
                "error": error.msg,
                "line": error.lineno
            }
