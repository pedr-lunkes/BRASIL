#ifndef CONFIG_H
#define CONFIG_H

#include "Types.h"
#include <vector>
#include <string>
using namespace std;

struct Config {
    int nIndv = 100;           
    int nMortosCat = 95;       
    double pCat = 0.01;        
    
    int nWaypoints = 100;      
    int nJuntas = 3;
    int nGenes; // Calculado no construtor

    // Quantidades de gerações que serão mandados para o print (simulador)
    int printGeracoes = 3;

    Obstaculo bolaDeDemolicao = {10.0, 5.0, 5.0, 5.0}; 
    vector<double> poseInicial = {0.0, 90.0, 0.0};
    
    // Limites
    vector<double> baseLmin = {-180.0, 0.0, 0.0};
    vector<double> baseLmax = {180.0, 90.0, 180.0};
    vector<double> speed = {12.0, 3.0, 6.0};
    
    // Mutação
    double pMutPos = 0.5;          
    vector<double> mutBase = {0.4, 0.1, 0.2};
    vector<double> incMutBase = {1, 0.25, 0.5};


    int minEstag = 1;   
    
    // Catástrofe e Seleção
    string _cat = "_cat_dis"; 
    int minEstagCat = 5;
    string _sel = "_sel_rol"; 

    // Probabilidades
    vector<double> listaPNumGene; 
    vector<double> listaPCadaGene;

    Config(); // Construtor
};

// Declaração da variável global 'c' (definida no .cpp)
extern Config c;

#endif
