import os

class TemplateParser:
    def __init__(self, language: str=None, default_language: str="en"):

        self.current_directory = os.path.dirname(os.path.abspath(__file__))
        self.default_language = language if language else default_language
        self.language = default_language

    def set_language(self, language: str= 'en'):
        lang_path = os.path.join(self.current_directory, "locales", language)

        if os.path.exists(lang_path):
            self.language = language

    def get_template_path_by_lang(self, language: str):

        template_path = os.path.join(self.current_directory, "locales", language)

        if not os.path.exists(template_path):
            template_path = os.path.join(self.current_directory, "locales", self.default_language)

        return template_path

    def get(self, group: str, key: str, vars: dict = {}):
        template_path = self.get_template_path_by_lang(self.language)
        template_file = os.path.join(template_path, f"{group}.py")

        if not os.path.exists(template_file):
            template_path = self.get_template_path_by_lang(self.default_language)
            template_file = os.path.join(template_path, f"{group}.py")

        if not os.path.exists(template_file):
            raise FileNotFoundError(f"Template file '{template_file}' not found.")
        
        # Load the template file as a module
        module = __import__(f"stores.llm.templates.locales.{self.language}.{group}", fromlist=[group])

        print("module is", module)

        if not module:
            raise ImportError(f"Failed to import template module '{template_file}'.")

        # Get the template from the module
        if hasattr(module, key):
            from string import Template
            template= getattr(module, key)
            print("key is", key)
            print("template is instance of Template:", isinstance(template, Template))
            return template.substitute(vars)
        else:
            raise AttributeError(f"Template '{key}' not found in '{template_file}'.")


        

